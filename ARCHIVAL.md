# Archival readiness — pending project completion

The root README states that the static all-language drafts have no final native release acceptance. This is an unfinished project, so the 2026-11-03 source-only archive audit does not close it or remove its existing working data.

Packaging readiness was verified with both normal platform builders (`helltaker-macos-build`, `helltaker-windows-build`) and authenticated cold restoration of all 60 pack files (`helltaker-cold-input-appledouble-restore`). These checks do not establish game/runtime or visual acceptance.

For a future completed-project archive, `archival-inputs.json` pins the exact draft installers and every required pack. Restore them with `python3 -B scripts/restore_archival_inputs.py`; then use `zsh installer/Scripts/build-app.sh` and `zsh installer/Windows/Scripts/build-app.sh`. Standard packaging needs Python 3.9+, Swift/Command Line Tools and MinGW-w64. Creating new Unity deltas still needs the pinned native environment, original game and owning workflow.

Preserve the authored translations/glossaries, fonts/licenses, existing evidence and intermediate inputs until the whole project is accepted. No existing draft, screenshot or game asset was deleted during this archival readiness check.
