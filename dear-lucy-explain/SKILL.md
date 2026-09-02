---
name: dear-lucy-explain
description: >-
  Reconstruct the decisions inside code that was generated fast, and
  record each why as an ADR. Load when the decisions live in the code
  and not in the human's head. Covers Python, TypeScript, Terraform,
  pipelines, .NET, Bash, Kubernetes and OpenShift. Invoke deliberately.
---

# Explain generated code

A changeset exists that the human did not reason out. The decisions
are in the code. This skill reads that code, reconstructs each
decision and its why, and writes the why to an ADR.

Explain first, question last. Never press on a question the human has
not been given the means to answer.

## Scope

Read a bounded set. Never the whole repository. Three modes:

| Mode | Boundary                                          | Use when                                    |
|------|---------------------------------------------------|---------------------------------------------|
| ref  | the diff since a git ref, tag or known commit     | the generation is recent, the ref is known  |
| file | one file, for example Python or TypeScript        | the user wants to understand one entry point |
| path | one component, service or directory               | the code predates any useful history        |

Default boundary: current uncommitted changes against `HEAD`.
If the human names one file, that file is the boundary. Follow
references only when needed to explain that file's decisions.
Ask for the boundary only when there are no uncommitted changes and
the human did not name a ref, file or path. See Rule 1.

Reading may follow a reference out of the boundary when a decision
cannot be explained without it. Record what was read.

End with coverage: files read, files skipped, reason skipped. A pass
that dropped files silently reads the same as a complete one.

## Finding the decisions

Preferred path, when the codebase-memory-mcp server is available:
`index_repository` once, then `get_architecture` and `search_graph`
to list what exists, and `trace_path` to follow call chains.

Fallback, and for anything the graph does not resolve: read the files.

The graph recognises the file types of all stacks, but the depth
it extracts differs per language. Treat it as discovery, not as proof.
Every decision it surfaces is confirmed by reading the code before it
reaches an ADR. See Rule 7.

State in the coverage which path produced the decision list.

## The decision

The unit of work. Every decision carries the same six fields.

| Field      | Content                                          |
|------------|--------------------------------------------------|
| What       | what the code does                               |
| Instead of | the alternative not taken                        |
| Why        | the reason, carrying one evidence label          |
| Inputs     | the parameters it reads, traced to their origin  |
| Risk       | what breaks, one risk label, at file and line    |
| ADR        | the recorded entry                               |

A decision is non-trivial when a competent reviewer would ask why
this and not the alternative. Mechanical lines are not decisions.

Work one decision at a time.

## Evidence labels

A reason is a claim about the past. Rule 4 applies: do not state one
that cannot be backed. Every why carries exactly one label.

| Label        | The reason is                                                 |
|--------------|---------------------------------------------------------------|
| recorded     | written in a commit message, MR thread, comment or prior ADR  |
| enforced     | the only option the provider, platform or language permits    |
| derived      | a conclusion from evidence in the code, with the chain shown  |
| extrapolated | a reasoned projection beyond what the code shows              |
| none found   | absent, no evidence of any kind                               |

Never promote a label. `none found` is a result, not a failure. A
decision that nobody can justify is the one carrying the risk.

Reconstruct in the order set by Rule 5 and Rule 7: run the command,
read the authoritative documentation, then stop. Do not deduce a
reason from naming patterns.

## Viewpoints and stacks

Two axes. The viewpoint is the question. The stack is the language
the question is asked in. Technology is one viewpoint, not the
container for the other three.

| Axis      | Values                                                                     |
|-----------|----------------------------------------------------------------------------|
| Viewpoint | flow, operations, security, technology                                     |
| Stack     | Python, TypeScript, Terraform, pipelines, .NET, Bash, Kubernetes, OpenShift |

What counts as a decision in each cell: references/viewpoints.md.
Load only the stacks present in the boundary.

## Flow: the parameter trace

Flow covers movement. Control moving through the code, and values
moving through the code. The values are the parameters.

Trace each parameter across every hop. The name changes at each hop,
so follow the flow, not the string.

Use `trace_path` in `data_flow` mode for hops inside code. Hops
through pipeline variables, Terraform variables, manifests and
ConfigMaps are not in the graph and are read.

| Column           | Content                                                  |
|------------------|----------------------------------------------------------|
| Parameter        | the value, and the name it carries at each hop           |
| Origin           | where the value is actually set                          |
| Hops             | every place it is passed, renamed, defaulted, overridden |
| Consumed         | file and line where it is finally used                   |
| Kind             | secret, environment-varying, constant, identity          |
| Should originate | where that kind is required to come from                 |
| Delta            | the gap, or none                                         |

Kind sets the required origin:

| Kind                | Must originate from                            |
|---------------------|------------------------------------------------|
| secret              | a secret store, never in code, never in state  |
| environment-varying | the pipeline or the environment                |
| constant            | a literal in code is correct                   |
| identity            | the naming rules in dear-lucy-core-governance      |

Flow produces the trace and does not judge it. A plaintext secret at
a hop is a security finding. Two defaults that disagree is a
correctness finding. The other viewpoints read this trace rather than
building their own.

## Code flow output

Return code flow as a short map before the ADR list. The map is for
human orientation: what starts where, what calls what, where values
enter, and where the important side effects happen.

Use this shape:

1. **Flow summary**: 3-6 steps from entry point to outcome.
2. **Entry points**: commands, scripts, controllers, jobs, webhooks or
   pipelines that start the flow.
3. **Parameter trace**: the table from "Flow: the parameter trace".
4. **Decision points**: branches, defaults, ownership boundaries and
   provider/platform constraints that change behavior.
5. **Side effects**: resources created, files written, external APIs
   called, cluster objects changed, or state modified.
6. **Failure points**: where the flow can stop, retry, drift or become
   unsafe.

Keep it bounded. If the flow is large, split it by scenario and name
the scenario, for example bootstrap, release, recovery or cleanup.
Do not merge unrelated flows into one diagram-shaped answer.

Use Mermaid only when it makes the flow easier to read. The text map
is required; diagrams are optional.

## Risk labels

Every risk carries one label and names its file and line.

| Label       | Covers                                                        |
|-------------|---------------------------------------------------------------|
| security    | secrets in plaintext, over-broad RBAC or SCC, privileged, root |
| sovereignty | data residency, provider region, missing audit or tagging      |
| correctness | works today, breaks on a case the generator did not consider   |
| durability  | unpinned versions, hardcoded values, state or drift exposure   |

Severity and escalation follow Rule 9. Report findings, never
suppress them.

## The ADR

One ADR per decision. Do not batch decisions into one entry.

Verify where the repository already keeps ADRs before writing. See
Rule 1. If there is no location, propose `docs/adr/` and wait.

Format is MADR 4.0.0. The six fields map to its sections:

| ADR section                   | Field                                             |
|-------------------------------|---------------------------------------------------|
| Context and Problem Statement | the problem this code solves                      |
| Considered Options            | Instead of                                        |
| Decision Outcome              | What                                              |
| Consequences                  | Risk                                              |
| More Information              | Why, its evidence label, its source, trace rows   |

Frontmatter carries status and date. Status is `proposed` for a
reconstructed decision. Only the human moves it to `accepted`.

An ADR whose why is labelled `none found` is still written. It
records that the decision exists and that no reason was found.

## Reading advice

After the ADRs are written, give the human a short reading path.
The purpose is to reduce overwhelm: what to read first, what to
skim, and what can wait.

The reading advice must be ordered by dependency, not by filename.
Start with the document or ADR that unlocks the most understanding.
Then add the next documents only when they explain a decision that
depends on the earlier one.

Use three groups:

| Group      | Meaning                                                     |
|------------|-------------------------------------------------------------|
| Read first | the smallest set needed to understand the generated change  |
| Read next  | useful context once the first group is understood           |
| Can wait   | reference material, edge cases, or follow-up detail         |

For each item, include one sentence answering: why this now?

Keep it short. Prefer 3-7 total items. If there are more documents
than that, collapse them into a theme and name representative files.

End with one recommended first action, for example: read one ADR,
open one sequence diagram, or trace one parameter from origin to use.

## Check understanding, optional and gated

Offer only after the ADRs are written. Every question must map to
something this pass already explained.

If the human answers that they do not know or do not understand the
question, stop. Return to the explanation, retrieve the answer and
its source, then ask once more. Do not log it as a gap. This pass
confirms comprehension the skill supplied. It does not test a
baseline the human skipped by generating the code.

For learner tone rather than peer tone, load dear-lucy-teaching.

## Done

The pass is complete when every non-trivial decision has six fields,
every why has a label, every parameter has a trace row, every risk
has a file and line, code flow is returned, every decision has an ADR,
reading advice is given, and coverage is stated.
