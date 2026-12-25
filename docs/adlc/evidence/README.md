# Sanitized evidence kept with the checkpoint

Copies of evidence that otherwise lives only on the author's machine (outside this repository). Raw session transcripts, hook logs and generated settings are **not** included: they contain local paths and conversation content.

| Path | What | Limits |
|---|---|---|
| `a005-control-fixture/` | The frozen A-005 baseline artifacts (spec, checklist, plan, test plan, research) and the G1 approval record. | The fixture's original README and manifest, transcripts, session evidence and tooling snapshot stay local (see the checkpoint section of `../adoption-notes.md`). **Correction:** the original README says the default cache is "a legacy leftover no mounted list uses"; that was not verified and is wrong (`m3-g3-milestone/ERRATUM-A005.md`). The frozen artifacts are unchanged. |
| `m3-g3-milestone/` | Milestone report, design notes, execution checklist, A-005 erratum, and the logs of the full suite, the mutation check and the real-Claude headless guard. | Logs are from the M3 verification runs at working-tree level, before this checkpoint commit. `FINAL-REPORT.md` was written before the checkpoint; where it disagrees with `../adoption-notes.md` section C8, C8 wins. |
