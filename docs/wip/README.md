# Requires validation

Documents here may still be useful but have **not been checked against the current code**. Treat every statement as a
lead to verify in the source, not as fact. Verified knowledge is in [`../architecture/INDEX.md`](../architecture/INDEX.md);
historical material is in [`../archive/`](../archive/README.md).

| Document | Purpose | Known problems |
|---|---|---|
| [`COLLECTIONVIEW_INTERNALS.md`](COLLECTIONVIEW_INTERNALS.md) | Implementation reference for `CollectionView.tsx`: rendering pipeline, sticky mechanics, insets, mutation API, codegen, identity | Describes the file's pre-move path; approximate line numbers ([DD-15](../engineering/doc-debt.md)) |
| [`BACKLOG.md`](BACKLOG.md) | Product backlog and bug root causes (last updated 2026-06-13) | Statuses unverified ([DD-16](../engineering/doc-debt.md)) |
| [`native-sanity-checklist.md`](native-sanity-checklist.md) | Steps after native changes: package link, pods, codegen, clean build, log gates | Refers to removed wrapper files; not re-run ([DD-17](../engineering/doc-debt.md)) |

When a document is validated, move its content into `docs/architecture/` or `docs/engineering/`; when it is
superseded, `git mv` it to `docs/archive/` and add it to the archive index.
