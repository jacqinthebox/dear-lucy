"""Chat UI that anonymizes each prompt and only sends it after user approval.

Flow: type prompt -> Presidio detects PII -> review anonymized text and the
replacement table -> Approve sends it to the LLM, Discard drops it.
Only anonymized text is ever sent, including the chat history.
"""

import os

import gradio as gr
from anonymizer import Anonymizer
from openai import OpenAI, OpenAIError

MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

# OpenAI-compatible client. Reads OPENAI_API_KEY and OPENAI_BASE_URL.
# Azure OpenAI: OPENAI_BASE_URL=https://<resource>.openai.azure.com/openai/v1/
# and LLM_MODEL=<deployment name>.
client = OpenAI()

# One instance for the whole app, so placeholders stay stable across turns.
anonymizer = Anonymizer()


def review(prompt, history):
    """Step 1: anonymize and show the result for approval."""
    if not prompt.strip():
        return gr.update(), gr.update(), gr.update(), gr.update(visible=False), prompt
    anonymized, rows = anonymizer.anonymize(prompt)
    return "", anonymized, rows, gr.update(visible=True), prompt


def approve(anonymized, history):
    """Step 2: send the anonymized prompt plus anonymized history."""
    history = history + [{"role": "user", "content": anonymized}]
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    try:
        reply = client.chat.completions.create(model=MODEL, messages=messages)
        answer = reply.choices[0].message.content or ""
    except OpenAIError as exc:  # show API errors in the chat instead of crashing
        answer = f"Error from LLM: {exc}"
    history = history + [{"role": "assistant", "content": answer}]
    return history, "", [], gr.update(visible=False)


def discard(original):
    """Drop the pending prompt and put the original back in the input box."""
    return original, "", [], gr.update(visible=False)


with gr.Blocks(title="Anonymized chat") as demo:
    gr.Markdown(f"### Anonymized chat\nModel: `{MODEL}`")
    chatbot = gr.Chatbot(height=500, label="Chat (as sent, anonymized)")
    prompt_box = gr.Textbox(
        placeholder="Type a message and press Enter", show_label=False
    )
    original_state = gr.State("")

    with gr.Group(visible=False) as review_panel:
        anon_box = gr.Textbox(
            label="Anonymized prompt (this is what will be sent)", lines=4
        )
        table = gr.Dataframe(
            headers=["Placeholder", "Type", "Original"],
            label="Replacements",
            interactive=False,
        )
        with gr.Row():
            approve_btn = gr.Button("Approve and send", variant="primary")
            discard_btn = gr.Button("Discard")

    prompt_box.submit(
        review,
        [prompt_box, chatbot],
        [prompt_box, anon_box, table, review_panel, original_state],
    )
    approve_btn.click(
        approve, [anon_box, chatbot], [chatbot, anon_box, table, review_panel]
    )
    discard_btn.click(
        discard, [original_state], [prompt_box, anon_box, table, review_panel]
    )


if __name__ == "__main__":
    # Bind to localhost only: the UI shows the original values.
    demo.launch(server_name="127.0.0.1")
