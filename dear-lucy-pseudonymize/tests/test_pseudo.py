"""Tests for pseudo.py. All data is invented: Fabrikam, example.org, RFC 5737."""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

import openpyxl
import pseudo
import pytest
from docx import Document
from openpyxl.chart import BarChart, Reference
from pptx import Presentation
from pptx.util import Inches

EMAIL = "jana.testperson@example.org"
IP = "192.0.2.10"
GUID = "11111111-2222-4333-8444-555555555555"
URL = "https://portal.fabrikam.example.org/start"
MD = f"""# Fabrikam rollout

Contact {EMAIL} at {IP}. Tenant {GUID}.
See {URL} for the plan. Fabrikam owns it. FABRIKAM again.
"""
YAML = f"""host: {IP}
owner: {EMAIL}
"""


@pytest.fixture
def root(tmp_path: Path) -> Path:
    originals = tmp_path / "originelen"
    (originals / "docs").mkdir(parents=True)
    (originals / "notes.md").write_text(MD, encoding="utf-8")
    (originals / "docs" / "cfg.yaml").write_text(YAML, encoding="utf-8")
    (tmp_path / "names.txt").write_text(
        "# forced names\nFabrikam\nNorthwind Traders\nJana Testperson\n",
        encoding="utf-8",
    )
    return tmp_path


def run(*argv: str) -> int:
    return pseudo.main(list(argv))


def make_docx(path: Path) -> None:
    doc = Document()
    doc.core_properties.author = "Jana Testperson"
    doc.add_paragraph(f"Mail {EMAIL} about Northwind Traders.")
    split = doc.add_paragraph()
    split.add_run("Run split: North").bold = True
    split.add_run("wind Traders ends here")
    table = doc.add_table(rows=1, cols=1)
    table.cell(0, 0).text = f"Server {IP}"
    doc.sections[0].header.paragraphs[0].text = "Header Fabrikam"
    doc.add_paragraph("link").add_run("x")
    doc.save(str(path))


def make_xlsx(path: Path, chart: bool = False) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Fabrikam costs"
    ws["A1"] = f"Owner {EMAIL}"
    ws["B1"] = 42
    ws["A2"] = '=CONCATENATE(A1,"Northwind Traders")'
    if chart:
        bars = BarChart()
        bars.add_data(Reference(ws, min_col=2, min_row=1, max_row=1))
        ws.add_chart(bars, "D2")
    wb.properties.creator = "Jana Testperson"
    wb.save(path)


def make_pptx(path: Path) -> None:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = "Fabrikam kickoff"
    box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(4), Inches(1))
    box.text_frame.text = f"Host {IP}"
    table = slide.shapes.add_table(1, 1, Inches(1), Inches(4), Inches(4), Inches(1))
    table.table.cell(0, 0).text = EMAIL
    slide.notes_slide.notes_text_frame.text = "Note for Northwind Traders"
    prs.save(str(path))


# --- text engine -----------------------------------------------------------


def test_tokens_have_vomit_shapes(root: Path) -> None:
    mapping = pseudo.Mapping()
    pseudo.scan(MD, "notes.md", mapping)
    assert mapping.real_to_fake[EMAIL] == "user001@example.com"
    assert mapping.real_to_fake[IP] == "10.254.0.2"
    assert mapping.real_to_fake[GUID] == "00000000-0000-4000-8000-000000000001"
    assert mapping.real_to_fake[URL].startswith("https://example")


def test_structural_and_placeholder_values_are_skipped() -> None:
    mapping = pseudo.Mapping()
    for value in ("metadata", "spec.template", "example.local", "${var.x}", "true"):
        assert not mapping.add(value, "resource")
    assert mapping.real_to_fake == {}


def test_text_round_trip(root: Path) -> None:
    assert run("apply", str(root)) == 0
    assert run("restore", str(root)) == 0
    pseudo_md = (root / "pseudo" / "notes.md").read_text(encoding="utf-8")
    for real in (EMAIL, IP, GUID, "fabrikam", "FABRIKAM"):
        assert real.lower() not in pseudo_md.lower()
    assert "Customer-001" in pseudo_md
    restored = (root / "depseudo" / "docs" / "cfg.yaml").read_text(encoding="utf-8")
    assert restored == YAML
    assert run("verify", str(root)) == 0


def test_case_variants_are_masked_and_restored_exactly(root: Path) -> None:
    run("apply", str(root))
    shared = (root / "pseudo" / "notes.md").read_text(encoding="utf-8")
    assert "FABRIKAM" not in shared.upper()
    run("restore", str(root))
    restored = (root / "depseudo" / "notes.md").read_text(encoding="utf-8")
    assert restored == MD
    assert run("verify", str(root)) == 0


def test_mapping_is_stable_across_runs(root: Path) -> None:
    run("apply", str(root))
    first = (root / "mapping.json").read_text(encoding="utf-8")
    (root / "originelen" / "more.md").write_text(
        "Also 203.0.113.9 and jana.testperson@example.org\n", encoding="utf-8"
    )
    run("apply", str(root), "--force")
    second = json.loads((root / "mapping.json").read_text(encoding="utf-8"))
    for real, fake in json.loads(first).items():
        assert second[real] == fake
    assert second["203.0.113.9"] == "10.254.0.3"


def test_forced_replacement_is_used(root: Path) -> None:
    (root / "names.txt").write_text("Fabrikam=Acme\n", encoding="utf-8")
    run("apply", str(root))
    text = (root / "pseudo" / "notes.md").read_text(encoding="utf-8")
    assert "Acme" in text
    assert "Fabrikam" not in text


def test_file_and_folder_names_are_mapped_and_restored(root: Path) -> None:
    folder = root / "originelen" / "Fabrikam plans"
    folder.mkdir()
    (folder / "Fabrikam budget.txt").write_text("budget\n", encoding="utf-8")
    run("apply", str(root))
    assert (root / "pseudo" / "Customer-001 plans" / "Customer-001 budget.txt").exists()
    run("restore", str(root))
    assert (root / "depseudo" / "Fabrikam plans" / "Fabrikam budget.txt").exists()
    assert run("verify", str(root)) == 0


def test_dry_run_writes_nothing(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run("apply", str(root), "--dry-run") == 0
    assert not (root / "pseudo").exists()
    assert not (root / "mapping.json").exists()
    assert "dry run" in capsys.readouterr().out


def test_existing_output_needs_force(root: Path) -> None:
    run("apply", str(root))
    with pytest.raises(SystemExit):
        run("apply", str(root))
    assert run("apply", str(root), "--force") == 0


def test_new_tokens_avoid_values_in_the_originals(root: Path) -> None:
    (root / "originelen" / "clash.md").write_text(
        f"Literal 10.254.0.2 stays. Real {IP}.\n", encoding="utf-8"
    )
    run("apply", str(root))
    mapping = json.loads((root / "mapping.json").read_text(encoding="utf-8"))
    assert mapping[IP] != "10.254.0.2"
    run("restore", str(root))
    assert run("verify", str(root)) == 0


def test_non_utf8_and_binary_files_are_skipped(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (root / "originelen" / "latin.txt").write_bytes("caf\xe9".encode("latin-1"))
    (root / "originelen" / "scan.pdf").write_bytes(b"%PDF-1.7 Fabrikam")
    run("apply", str(root))
    out = capsys.readouterr().out
    assert "latin.txt: not UTF-8" in out
    assert "scan.pdf: unsupported type" in out
    assert not (root / "pseudo" / "scan.pdf").exists()


def test_office_files_that_do_not_open_are_skipped(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A label-encrypted Office file is no zip. It is listed, never copied."""
    for name in ("locked.docx", "locked.xlsx", "locked.pptx"):
        (root / "originelen" / name).write_bytes(b"\xd0\xcf\x11\xe0 rights managed")
    assert run("apply", str(root)) == 0
    out = capsys.readouterr().out
    for name in ("locked.docx", "locked.xlsx", "locked.pptx"):
        assert f"{name}: {pseudo.NOT_A_PACKAGE}" in out
        assert not (root / "pseudo" / name).exists()
    assert (root / "pseudo" / "notes.md").exists()


def test_show_masks_real_values(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    run("apply", str(root))
    capsys.readouterr()
    run("show", str(root))
    masked = capsys.readouterr().out
    assert EMAIL not in masked
    assert "user001@example.com" in masked
    run("show", str(root), "--real")
    assert EMAIL in capsys.readouterr().out


def test_verify_fails_on_leftover_and_on_changed_restore(root: Path) -> None:
    run("apply", str(root))
    run("restore", str(root))
    (root / "pseudo" / "notes.md").write_text(f"leak {IP}\n", encoding="utf-8")
    assert run("verify", str(root)) == 1


def test_verify_fails_when_depseudo_differs(root: Path) -> None:
    run("apply", str(root))
    run("restore", str(root))
    (root / "depseudo" / "docs" / "cfg.yaml").write_text("changed\n", encoding="utf-8")
    assert run("verify", str(root)) == 1


# --- Office handlers -------------------------------------------------------


def office_root(root: Path) -> Path:
    originals = root / "originelen"
    make_docx(originals / "plan Fabrikam.docx")
    make_xlsx(originals / "costs.xlsx")
    make_pptx(originals / "deck.pptx")
    return root


def test_docx_round_trip(root: Path) -> None:
    make_docx(root / "originelen" / "plan.docx")
    assert run("apply", str(root)) == 0
    shared = pseudo.HANDLERS["docx"].extract(root / "pseudo" / "plan.docx")
    for real in (EMAIL, IP, "Northwind", "Fabrikam", "Jana"):
        assert real not in shared
    run("restore", str(root))
    original = pseudo.HANDLERS["docx"].extract(root / "originelen" / "plan.docx")
    restored = pseudo.HANDLERS["docx"].extract(root / "depseudo" / "plan.docx")
    assert restored == original
    assert run("verify", str(root)) == 0


def test_docx_name_split_over_runs_is_flattened_and_reported(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    make_docx(root / "originelen" / "plan.docx")
    run("apply", str(root))
    assert "paragraphs flattened" in capsys.readouterr().out
    shared = pseudo.HANDLERS["docx"].extract(root / "pseudo" / "plan.docx")
    assert re.search(r"Run split: Customer-\d{3} ends here", shared)


def test_xlsx_round_trip_and_sheet_name(root: Path) -> None:
    make_xlsx(root / "originelen" / "costs.xlsx")
    run("apply", str(root))
    wb = openpyxl.load_workbook(root / "pseudo" / "costs.xlsx")
    assert wb.sheetnames == ["Customer-001 costs"]
    assert EMAIL not in str(wb.active["A1"].value)
    assert wb.active["B1"].value == 42
    run("restore", str(root))
    restored = openpyxl.load_workbook(root / "depseudo" / "costs.xlsx")
    assert restored.sheetnames == ["Fabrikam costs"]
    assert restored.active["A1"].value == f"Owner {EMAIL}"
    assert restored.properties.creator == "Jana Testperson"
    assert run("verify", str(root)) == 0


def test_xlsx_charts_are_rewritten_and_reported(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    make_xlsx(root / "originelen" / "costs.xlsx", chart=True)
    run("apply", str(root))
    assert "charts rewritten by openpyxl" in capsys.readouterr().out
    with zipfile.ZipFile(root / "pseudo" / "costs.xlsx") as zf:
        assert any(n.startswith("xl/charts/") for n in zf.namelist())


def test_pptx_round_trip_with_table_and_notes(root: Path) -> None:
    make_pptx(root / "originelen" / "deck.pptx")
    run("apply", str(root))
    shared = pseudo.HANDLERS["pptx"].extract(root / "pseudo" / "deck.pptx")
    for real in (EMAIL, IP, "Northwind", "Fabrikam"):
        assert real not in shared
    run("restore", str(root))
    original = pseudo.HANDLERS["pptx"].extract(root / "originelen" / "deck.pptx")
    restored = pseudo.HANDLERS["pptx"].extract(root / "depseudo" / "deck.pptx")
    assert restored == original
    assert run("verify", str(root)) == 0


def test_office_hyperlink_targets_are_mapped(root: Path) -> None:
    doc = Document()
    part = doc.part
    rid = part.relate_to(
        URL,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    assert rid
    doc.add_paragraph("see link")
    doc.save(str(root / "originelen" / "link.docx"))
    run("apply", str(root))
    with zipfile.ZipFile(root / "pseudo" / "link.docx") as zf:
        rels = zf.read("word/_rels/document.xml.rels").decode("utf-8")
    assert "fabrikam" not in rels
    run("restore", str(root))
    assert run("verify", str(root)) == 0


def test_all_office_types_together(root: Path) -> None:
    office_root(root)
    assert run("apply", str(root)) == 0
    assert (root / "pseudo" / "plan Customer-001.docx").exists()
    assert run("restore", str(root)) == 0
    assert (root / "depseudo" / "plan Fabrikam.docx").exists()
    assert run("verify", str(root)) == 0


def test_url_keeps_no_trailing_punctuation() -> None:
    mapping = pseudo.Mapping()
    pseudo.scan("See (https://portal.fabrikam.example.org/start).", "a.md", mapping)
    assert "https://portal.fabrikam.example.org/start" in mapping.real_to_fake
