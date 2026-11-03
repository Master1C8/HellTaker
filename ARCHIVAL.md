# Source-only archival

Owner requested archival of the current Helltaker source on2026-11-03. Canonical
folder: /Users/antonkrutov/Desktop/HellTaker; private Master1C8/HellTaker main.
Keep all authored translation/glossary inputs, original English/source contracts,
editable fonts/licenses, app/native tooling/tests, current checkpoint/reference
and regression evidence closure. Unreferenced historical generated evidence and
old duplicated packs remain in unchanged Git history, outside the current tree.
No new runtime, editorial or visual acceptance is inferred by storage cleanup.

## Normal builds and restoration

```sh
zsh installer/Windows/Scripts/build-app.sh
zsh installer/Scripts/build-app.sh
```

Both builders automatically restore their own exact30-pack set from the existing
private recovery installers, using archival-inputs.json and the checksumming helper.
Mismatching existing files are preserved and rejected. Standard packaging requires
Python3.9+, Swift/Command Line Tools, MinGW-w64, ImageMagick and system packaging
utilities. Windows works without a prior Mac cache directory. Set a fresh
HELLTAKER_RELEASE_OUTPUT for each build and HELLTAKER_SWIFT_SCRATCH_PATH for a cold
Mac compiler scratch directory. No game/installer is launched.

For new Unity/font/text deltas use requirements-native.lock (CPython3.14.6) and the
owning source/native workflow. Exact source/macOS Steam build6791993 may be required
for full regeneration. Authored translation source and all19 font/license files
remain in Git. The existing retained Windows originals are separately pinned:

```sh
python3 -B scripts/restore_private_sources.py --group windows-originals
```

archival-sources.json retains that small original native input set without dumping
a complete game or work folder. Its source metadata and every binary are verified.
The English source file bytes are already embedded in resources/source.json.
Do not execute old scratch authoring/finalizer helpers to restore current source.

## Minimal GitHub recovery

The existing unpublished storage-recovery-2026-11-03 draft holds current Mac and
Windows installers, the current original screenshot evidence archive the current delivered screenshot originals and the small
Windows original-input capsule. RECOVERY-STORAGE.md pins historical screenshot
restoration; archival-inputs.json pins every platform pack and ARCHIVAL-EVIDENCE.json
records the verified storage set. Restore current delivered originals with
`python3 -B scripts/restore_private_sources.py --manifest ARCHIVAL-EVIDENCE.json --group current-screenshots`.
These27 path aliases contain15 distinct original images. Existing duplicate all30-pack ZIPs retire only
when source is pushed, cold restoration and both normal builds pass.

All original screenshot evidence remains byte exact, without a new visual review.
Historical/current technical acceptance limits are in the retained receipts; public
player guides are unchanged. No release is published and visibility/history remain
unchanged. No foreground game/capture, external model, worker, server or production
operation is part of this task.

After successful cold builds, remove generated Packs, all dist/build/cache/recovery
output and temporary environments again. Keep source, normal Git metadata and any
protected owner data only. The final storage verification is recorded separately.
