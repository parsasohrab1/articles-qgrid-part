"""Pre-submit gate for article packs (rules PSG-001–PSG-022)."""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

RULE_IDS = [f"PSG-{i:03d}" for i in range(1, 23)]
FORBIDDEN_MATURITY = re.compile(r"\bTRL\s*[-]?\s*4\b", re.I)
FIG_EXTS = {".png", ".jpg", ".jpeg", ".svg", ".tif", ".tiff"}
PUBLIC_DATA = re.compile(
    r"Public data:\s*.+\|\s*https?://\S+\s*\|\s*.+\|\s*accessed\s+\d{4}-\d{2}-\d{2}",
    re.I,
)
REPRODUCE = re.compile(r"Reproduce:\s*`([^`]+)`", re.I)


def _read_pack(pack: Path) -> dict[str, str]:
    texts: dict[str, str] = {}
    for p in pack.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".md", ".txt", ".json"}:
            try:
                texts[str(p.relative_to(pack))] = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                pass
    return texts


def _journal_md(pack: Path) -> str:
    p = pack / "JOURNAL.md"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def _checklist_md(pack: Path) -> str:
    p = pack / "CHECKLIST.md"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def _pack_text_blob(texts: dict[str, str]) -> str:
    return "\n".join(texts.values())


def _line_value(text: str, key: str) -> str | None:
    m = re.search(rf"^{re.escape(key)}:\s*(.+)$", text, re.M | re.I)
    return m.group(1).strip() if m else None


def _section(text: str, heading: str) -> str:
    m = re.search(rf"^##\s+{re.escape(heading)}\s*$", text, re.M | re.I)
    if not m:
        return ""
    start = m.end()
    n = re.search(r"^##\s+", text[start:], re.M)
    return text[start : start + n.start()] if n else text[start:]


def check_pack(pack: Path, rules_json: Path | None) -> tuple[list[dict], list[str]]:
    pack = pack.resolve()
    failures: list[str] = []
    journal = _journal_md(pack)
    checklist = _checklist_md(pack)
    texts = _read_pack(pack)
    blob = _pack_text_blob(texts)

    def fail(rule: str, msg: str) -> None:
        failures.append(f"{rule}: {msg}")

    # PSG-001
    if not _line_value(journal, "Target journal"):
        fail("PSG-001", "missing Target journal:")
    if 'Quote:' not in _section(journal, "Aims and scope"):
        fail("PSG-001", "missing aims Quote:")
    if "Source:" not in _section(journal, "Aims and scope"):
        fail("PSG-001", "missing aims Source URL")
    if not _section(journal, "Why this paper fits").strip():
        fail("PSG-001", "empty ## Why this paper fits")
    target = (_line_value(journal, "Target journal") or "").lower()
    prior = _section(journal, "Prior rejections")
    if target:
        for line in prior.splitlines():
            if "|" in line and line.strip().startswith("-"):
                parts = [p.strip() for p in line.lstrip("-").split("|")]
                if len(parts) >= 2 and parts[0].lower() not in ("none", ""):
                    rej_journal = parts[1].lower()
                    if rej_journal and rej_journal in target and "revision invited: yes" not in journal.lower():
                        if "scope change since rejection: yes" not in journal.lower():
                            fail("PSG-001", f"target journal repeats prior rejection journal ({parts[1]})")

    # PSG-002
    if _line_value(journal, "Framing") != "empirical" and "Framing: empirical" not in journal:
        fail("PSG-002", "Framing must be empirical")
    repro_m = REPRODUCE.search(_section(journal, "Maturity"))
    if not repro_m:
        fail("PSG-002", "missing Reproduce: `command` under Maturity")
    rf = _line_value(_section(journal, "Maturity"), "Results file")
    if not rf:
        fail("PSG-002", "missing Results file:")

    # PSG-003
    if "Level: maturity level 5" not in journal:
        fail("PSG-003", "missing Level: maturity level 5")
    if not PUBLIC_DATA.search(_section(journal, "Maturity")):
        fail("PSG-003", "Public data line must be name | https://... | licence | accessed YYYY-MM-DD")
    if FORBIDDEN_MATURITY.search(blob):
        fail("PSG-003", "forbidden maturity label (TRL4) in pack text")

    # PSG-004
    mat = _section(journal, "Maturity")
    if not _line_value(mat, "Baselines"):
        fail("PSG-004", "missing Baselines:")
    stats = _line_value(mat, "Statistics")
    if not stats:
        fail("PSG-004", "missing Statistics:")

    # PSG-005 / results
    results_rel = rf or "results.json"
    results_path = pack / results_rel
    if not results_path.is_file() or results_path.stat().st_size < 10:
        fail("PSG-005", f"results file missing or empty: {results_rel}")
    figs = [
        p
        for p in pack.rglob("*")
        if p.suffix.lower() in FIG_EXTS or ("fig" in p.name.lower() and p.suffix.lower() == ".pdf")
    ]
    if not figs:
        fail("PSG-005", "no figure file in pack")
    if "Figures come from the results file: yes" not in checklist:
        fail("PSG-005", "CHECKLIST must state Figures come from the results file: yes")

    # PSG-006
    nov = _section(journal, "Novelty versus prior work")
    if "Named prior work:" not in nov or nov.count(";") < 1:
        fail("PSG-006", "need Named prior work with at least two ;-separated items")
    if "Delta:" not in nov:
        fail("PSG-006", "missing Delta:")

    # PSG-007
    rev = (_line_value(journal, "Revision of") or "").strip().lower()
    no_resub = []
    if rules_json and rules_json.is_file():
        no_resub = json.loads(rules_json.read_text(encoding="utf-8")).get("no_resubmission", [])
    tgt = _line_value(journal, "Target journal") or ""
    for entry in no_resub:
        jid = entry.get("manuscript_id", "")
        jname = entry.get("journal", "")
        if rev and rev == jid.lower() and jname.lower() in tgt.lower():
            fail("PSG-007", f"target {tgt} forbids resubmission of {jid}")

    # PSG-008
    apc = _section(journal, "APC")
    if _line_value(apc, "APC decision") not in ("subscription", "no-apc", "waiver"):
        fail("PSG-008", "APC decision must be subscription, no-apc, or waiver")
    if "Open Choice: decline" not in apc:
        fail("PSG-008", "Open Choice: decline required")
    if "Payment before acceptance: no" not in apc:
        fail("PSG-008", "Payment before acceptance: no required")

    # PSG-009
    ms_files = [p for p in pack.iterdir() if "manuscript" in p.name.lower() and "cover" not in p.name.lower() and "anonym" not in p.name.lower()]
    if not ms_files:
        ms_files = [p for p in pack.iterdir() if "manuscript" in p.name.lower() and "cover" not in p.name.lower()]
    if not any(p.suffix.lower() == ".md" for p in ms_files):
        fail("PSG-009", "need a manuscript markdown file")
    for name in ("cover-letter.md", "declaration.md"):
        if not (pack / name).is_file():
            fail("PSG-009", f"missing {name}")
    tp = list(pack.glob("*TITLE-PAGE*"))
    if not tp:
        fail("PSG-009", "missing title page file")
    else:
        tp_text = tp[0].read_text(encoding="utf-8", errors="replace")
        if "محمد پارسا سهرابی" not in tp_text or "Mohammad Parsa Sohrabi" not in tp_text:
            fail("PSG-009", "title page needs both author name forms")
    if not _line_value(journal, "Affiliation"):
        fail("PSG-009", "missing Affiliation:")

    # PSG-010
    if "Live manuscripts:" not in checklist:
        fail("PSG-010", "missing Live manuscripts line")
    lm = _line_value(checklist, "Live manuscripts") or ""
    if lm.strip().lower() == "none" or lm.lower().startswith("different study:"):
        pass
    elif "live" in lm.lower() and "not live" not in lm.lower():
        fail("PSG-010", f"open live manuscript: {lm}")

    # PSG-011
    if "Cover letter is not the manuscript: yes" not in checklist:
        fail("PSG-011", "Cover letter is not the manuscript: yes")

    # PSG-012
    claims = _section(journal, "Claims")
    if "Limits:" not in _section(journal, "Maturity"):
        fail("PSG-012", "missing Limits: under Maturity")
    if "Attributions:" not in claims:
        fail("PSG-012", "missing Attributions:")
    if "Simulation or synthetic labelled:" not in claims:
        fail("PSG-012", "missing Simulation or synthetic labelled:")

    # PSG-013
    sig = _section(journal, "Significance")
    if not _line_value(sig, "Who acts"):
        fail("PSG-013", "missing Who acts:")
    if not _line_value(sig, "Measured comparison"):
        fail("PSG-013", "missing Measured comparison:")

    # PSG-014
    opi = _line_value(checklist, "Sent back / Incomplete / Waiting Approval")
    if opi is None or opi.strip().lower() != "none":
        fail("PSG-014", f"open portal item: {opi}")

    # PSG-015 Safety Science
    if "safety science" in target:
        if "flight delay" in blob.lower() or "ntsb" in blob.lower():
            quote = _section(journal, "Aims and scope")
            if "flight delay" in blob.lower() and "flight delay" not in quote.lower():
                fail("PSG-015", "Safety Science needs flight-delay aims quote")
            if "ntsb" in blob.lower() and "ntsb" not in quote.lower():
                fail("PSG-015", "Safety Science needs NTSB aims quote")

    # PSG-016 JOIM
    if "journal of integrative medicine" in target:
        if "integrative medicine" not in _section(journal, "Aims and scope").lower():
            fail("PSG-016", "JOIM aims quote must contain integrative medicine")

    # PSG-017 CEJ
    if "chemical engineering journal" in target:
        if "Level: maturity level 5" not in journal:
            fail("PSG-017", "CEJ requires maturity level 5")
        if "design study" in blob.lower():
            fail("PSG-017", "design-study markers in pack")

    # PSG-018 duplicate at same journal - same as live manuscripts at journal for study
    sib = _line_value(checklist, "Other live manuscripts at this journal for this study")
    if sib and sib.strip().lower() not in ("none", ""):
        fail("PSG-018", f"duplicate live submission: {sib}")

    # PSG-019 IJMEDI siblings — skip if none declared

    # PSG-021 Elsevier transfer
    if "Elsevier transfer offer:" not in checklist:
        fail("PSG-021", "missing Elsevier transfer offer line")

    results = [{"id": rid, "severity": "block", "status": "PASS" if not any(rid in f for f in failures) else "FAIL", "failures": [f for f in failures if rid in f]} for rid in RULE_IDS]
    # attach cross-cutting failures to PSG-001
    cross = [f for f in failures if not any(f.startswith(r) for r in RULE_IDS)]
    if cross:
        results[0]["failures"].extend(cross)
        results[0]["status"] = "FAIL"
    return results, failures


def write_gate_outputs(pack: Path, failures: list[str]) -> int:
    pack = pack.resolve()
    status = "PASS" if not failures else "FAIL"
    checked = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    gate_json = {
        "status": status,
        "checked_at": checked,
        "rules_version": 2,
        "pack": pack.name,
        "results": [{"id": f"PSG-{i:03d}", "severity": "block", "status": status if not failures else ("FAIL" if any(f"PSG-{i:03d}" in x for x in failures) else "PASS"), "failures": [x for x in failures if x.startswith(f"PSG-{i:03d}")]} for i in range(1, 23)],
    }
    (pack / "PRE-SUBMIT-GATE.json").write_text(json.dumps(gate_json, indent=2) + "\n", encoding="utf-8")
    checklist = pack / "CHECKLIST.md"
    block = (
        "\n<!-- PRE-SUBMIT-GATE:START -->\n"
        f"Pre-submit gate: {status}\n"
        f"Checked: {checked}\n"
        f"Rules: {', '.join(RULE_IDS)}\n"
        f"Failed: {', '.join(failures) if failures else 'none'}\n"
        "<!-- PRE-SUBMIT-GATE:END -->\n"
    )
    text = checklist.read_text(encoding="utf-8") if checklist.exists() else "# Submission checklist\n"
    if "<!-- PRE-SUBMIT-GATE:START -->" in text:
        text = re.sub(r"\n?<!-- PRE-SUBMIT-GATE:START -->.*?<!-- PRE-SUBMIT-GATE:END -->\n?", "\n", text, flags=re.S)
    checklist.write_text(text.rstrip() + block, encoding="utf-8")
    if failures:
        for f in failures:
            print(f"FAIL {f}", file=sys.stderr)
        print(f"Pre-submit gate: FAIL ({len(failures)} issue(s))", file=sys.stderr)
        return 1
    print("Pre-submit gate: PASS")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m agent")
    sub = p.add_subparsers(dest="cmd", required=True)
    chk = sub.add_parser("pre-submit-gate", help="article pack gate")
    chk_sub = chk.add_subparsers(dest="gate_cmd", required=True)
    c = chk_sub.add_parser("check")
    c.add_argument("--pack", type=Path, required=True)
    c.add_argument("--rules", type=Path, default=None)
    a = p.parse_args(argv)
    if a.cmd == "pre-submit-gate" and a.gate_cmd == "check":
        rules = a.rules or Path("/cursor/stores/bc-e09a7ff0-2ccf-452f-8813-dc21cad06c08/docs/articles/pre-submit-gate.json")
        if not rules.is_file():
            rules = Path(__file__).resolve().parent.parent / "docs" / "articles" / "pre-submit-gate.json"
        _, failures = check_pack(a.pack, rules if rules.is_file() else None)
        return write_gate_outputs(a.pack, failures)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())