# llm-eval-lab — grading candidate patches the auditable way

> A compact, fully reproducible harness showing how I evaluate AI-generated (or human) bug-fix patches: isolated test runs, a transparent rubric, and machine-readable verdicts. Built as a public work sample for LLM-evaluation / AI-training engineering roles.

## What it demonstrates

Evaluating model output is not "does it look right" — it's **evidence**. This repo takes one buggy function and two candidate fixes, and produces a defensible verdict for each:

```
patch             core    edge  score  verdict
------------------------------------------------------------
patch_a.py        4/4     4/4   100.0  ACCEPT
patch_b.py        4/4     3/4    78.8  REVISE — correct on core, fails edge cases
```

`patch_b` is the interesting one: it fixes the reported bug and **passes every happy-path test** — but drops a `max()` guard, so a contained interval silently shrinks its group. Exactly the kind of regression that slips through casual review of LLM output, and exactly why edge cases get their own rubric bucket.

## How it works

```
sample_task/
  intervals.py            # the original buggy module (touching intervals don't merge)
  patches/patch_a.py      # candidate fix A
  patches/patch_b.py      # candidate fix B (plausible, subtly wrong)
  tests/                  # pytest suite; test_edge_* prefix marks the edge bucket
evaluate.py               # isolates each patch in a temp workspace, runs pytest via
                          # junitxml, scores rubric.json, writes report.json
rubric.json               # correctness 60 / edge cases 25 / clarity 15 — all signals static
```

Principles (the same ones I apply in client evaluation work):

- **Deterministic** — no LLM in the grading loop; same inputs, same report.
- **Auditable** — every point traces to a test ID or a static signal, never vibes.
- **Honest verdicts** — passing core but failing edges is `REVISE`, not "mostly fine".

## Run it

```bash
python -m pip install pytest
python evaluate.py            # prints the table, writes report.json
```

or containerized:

```bash
docker build -t llm-eval-lab . && docker run --rm llm-eval-lab
```

## Related production work

- Offline OCR + vision-LLM extraction from industrial P&ID drawings — 97–99% recall scored against client ground truth ([case study](https://github.com/maowiz/pid-tag-extraction))
- TV dialogue speaker attribution, ~99.8% precision with reason-coded rejections ([case study](https://github.com/maowiz/tv-speaker-attribution))
- 9-agent autonomous engineering pipeline, 614 passing tests ([repo](https://github.com/maowiz/Agentic_SE_Team))

---

**Muhammad Maowiz Saleem** — [github.com/maowiz](https://github.com/maowiz) · [LinkedIn](https://www.linkedin.com/in/muhammad-maowiz-saleem) · maowizsaleem009@gmail.com
