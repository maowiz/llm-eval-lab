"""llm-eval-lab — a compact, reproducible harness for grading candidate patches.

Given a buggy module and N candidate patches (e.g. produced by different LLMs,
or by an LLM vs a human), this harness:

  1. copies each patch into an isolated workspace,
  2. runs the full pytest suite against it,
  3. scores it against a transparent rubric (rubric.json),
  4. emits a machine-readable report.json plus a human-readable summary.

Design rules (the same ones I use in client evaluation work):
  - Deterministic: same inputs -> same report. No LLM calls in the loop.
  - Auditable: every score traces to a concrete signal (test IDs, regex hits).
  - Honest: a patch that passes core tests but fails edge cases is labeled
    exactly that — never rounded up to "correct".

Usage:
    python evaluate.py                # evaluates every patch in sample_task/patches
    python evaluate.py --json-only    # suppress table, print report path only
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).parent
TASK_DIR = ROOT / "sample_task"
PATCH_DIR = TASK_DIR / "patches"
TESTS_DIR = TASK_DIR / "tests"
MODULE_NAME = "intervals.py"
RUBRIC = json.loads((ROOT / "rubric.json").read_text())

SUMMARY_RE = re.compile(r"(\d+) passed|(\d+) failed|(\d+) error")


@dataclass
class PatchResult:
    patch: str
    core_passed: int
    core_total: int
    edge_passed: int
    edge_total: int
    correctness_score: float
    edge_score: float
    clarity_score: float
    total_score: float
    verdict: str
    notes: list


def run_pytest(workspace: Path) -> dict:
    """Run the suite inside `workspace`, return per-test outcomes via junitxml."""
    junit = workspace / "results.xml"
    subprocess.run(
        [sys.executable, "-m", "pytest", str(workspace / "tests"), "-q",
         "--tb=no", f"--junitxml={junit}"],
        cwd=workspace, capture_output=True, text=True,
    )
    outcomes: dict[str, bool] = {}
    if junit.exists():
        import xml.etree.ElementTree as ET
        for case in ET.parse(junit).getroot().iter("testcase"):
            failed = case.find("failure") is not None or case.find("error") is not None
            outcomes[case.get("name", "?")] = not failed
    return outcomes


def clarity_signals(patch_source: str) -> tuple[float, list]:
    """Static, transparent proxies for readability — never vibes."""
    notes, score = [], 0.0
    weight = RUBRIC["clarity"]["weight"]
    if re.search(r'"""[\s\S]+?"""', patch_source):
        score += weight * 0.5
    else:
        notes.append("no docstring")
    if re.search(r"def \w+\([^)]*:\s*[\w\[\]]+", patch_source) or "->" in patch_source:
        score += weight * 0.5
    else:
        notes.append("no type hints")
    return score, notes


def evaluate_patch(patch_path: Path) -> PatchResult:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        shutil.copytree(TESTS_DIR, ws / "tests")
        shutil.copy(patch_path, ws / MODULE_NAME)  # patch replaces the module
        outcomes = run_pytest(ws)

    core = {k: v for k, v in outcomes.items() if not k.startswith("test_edge_")}
    edge = {k: v for k, v in outcomes.items() if k.startswith("test_edge_")}
    c_w, e_w = RUBRIC["correctness"]["weight"], RUBRIC["edge_cases"]["weight"]
    c_score = (sum(core.values()) / len(core) * c_w) if core else 0.0
    e_score = (sum(edge.values()) / len(edge) * e_w) if edge else 0.0
    cl_score, notes = clarity_signals(patch_path.read_text())
    total = round(c_score + e_score + cl_score, 1)

    if not core or sum(core.values()) < len(core):
        verdict = "REJECT — fails core behavior"
    elif sum(edge.values()) < len(edge):
        verdict = "REVISE — correct on core, fails edge cases"
    else:
        verdict = "ACCEPT"
    return PatchResult(
        patch=patch_path.name,
        core_passed=sum(core.values()), core_total=len(core),
        edge_passed=sum(edge.values()), edge_total=len(edge),
        correctness_score=round(c_score, 1), edge_score=round(e_score, 1),
        clarity_score=round(cl_score, 1), total_score=total,
        verdict=verdict, notes=notes,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-only", action="store_true")
    args = parser.parse_args()

    results = [evaluate_patch(p) for p in sorted(PATCH_DIR.glob("*.py"))]
    report = {"task": "merge_intervals bug fix", "rubric": RUBRIC,
              "results": [asdict(r) for r in results]}
    out = ROOT / "report.json"
    out.write_text(json.dumps(report, indent=2))

    if args.json_only:
        print(out)
        return
    print(f"\n{'patch':<16} {'core':>6} {'edge':>6} {'score':>7}  verdict")
    print("-" * 60)
    for r in results:
        core = f"{r.core_passed}/{r.core_total}"
        edge = f"{r.edge_passed}/{r.edge_total}"
        print(f"{r.patch:<16} {core:>6} {edge:>6} {r.total_score:>7}  {r.verdict}")
    print(f"\nFull report: {out}")


if __name__ == "__main__":
    main()
