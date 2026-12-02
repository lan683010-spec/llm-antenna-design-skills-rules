---
name: agent-workspace-hygiene
description: Organize Windows files for managed agent projects, including the D:\work layout, builds and simulations, temporary files, project closeout, read-only audits, and authorized permanent deletion. Keep ordinary chats and one-off files in the active agent's own workspace.
---

# Agent Workspace Hygiene

## Before writing

- For ordinary chats and one-off file requests, use the active agent's own workspace or the location the user specified. Skip project scaffolding, `MANIFEST.md`, and project audits for these requests. Apply the rest of the project workflow when the task explicitly creates or continues a project.
- Put new projects at `D:\work\<category>\<project>\`. Use one category level. Prefer an existing category that fits. Reuse an existing project directory and its assets. Preserve the layout and location of legacy projects.
- Use `01_src` for source and runnable simulation projects, `02_results` for deliverables, `03_input` for inputs, `04_docs` for documentation, `_tmp` for task intermediates, and `MANIFEST.md` for the index. Keep runnable simulation files directly in `01_src`. Put results directly in `02_results` or one grouping level below it for larger sets. Link a deliverable simulation project to its original in `01_src` from `MANIFEST.md`.
- Point the current build or solver process to `_tmp` as applicable with `TEMP`, `TMP`, `TMPDIR`, `PIP_CACHE_DIR`, `npm_config_cache`, and tool-specific settings. Keep `.venv`, `node_modules`, `__pycache__`, `.pytest_cache`, and `.git` out of `02_results`.
- If a write outside the project layout lacks authorization, identify its full path, purpose, estimated size, and retention period and obtain approval. Existing authorization applies to its stated scope. Use stable output names and Git or `04_docs\CHANGELOG.md` for revisions. Avoid adding version or duplicate suffixes such as `_v2`, `_final`, `_copy`, or `(1)` to the same deliverable. Preserve meaningful names and original input names.

## Before delivering

1. Verify the deliverables. Update `MANIFEST.md` with the project purpose, status, update date, and project-relative deliverable paths. Record any retained temporary items with their reason and retention period. An entry about retention records intent only. Skip manifest edits for a read-only task.
2. Inspect `_tmp` and clear only items covered by deletion authorization. Follow the deletion procedure below.
3. Run the audit using `scripts/audit.py` from **this skill's directory**, passing the absolute project path. Use `python -B "<skill-directory>\scripts\audit.py" "<project-path>"`. This is read-only. The audit resolves an explicitly supplied project root and scans its physical tree. It skips nested directory junctions and symbolic links so compatibility paths do not duplicate findings or scan their targets. Exit `0` means no errors, `1` means at least one error, and `2` means the path or initialization scope is invalid. Review warnings even when the exit code is `0`. Use `--init` only when the task calls for creating or filling in a standard project skeleton under `D:\work\`.
4. Report the full project and results paths, added, modified and deleted files with sizes, and any unresolved audit findings. For read-only work, report that the files were unchanged.

## Before deleting

- Verify the absolute targets, authorized scope, and items explicitly retained by the user. Verify resolved paths before any recursive operation. Keep the operation within the stated directory and use permanent deletion on Windows.
- If the user already authorized the exact scope, proceed. If the scope is unclear or expands, list the affected paths and wait for authorization. A manifest entry or audit finding alone grants no deletion authority.
