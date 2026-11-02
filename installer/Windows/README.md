# Windows installer

Windows adaptation of the Helltaker installer, using the native Windows UI,
PowerShell worker, Steam discovery and packaging pattern from
`StardewTranslationInstaller` revision
`f6dae4f494b4e2ef384af2ee82aad002c863ba78`. The base checkout is read-only.
The Windows build has the same all-language package, active-language picker,
original restoration and explicit Steam launch action as the Mac build.
It has no dependency downloads and does not start Helltaker during installation.

`HelltakerInstaller.c` retains the base's Win32 window/worker/error/folder flow.
The engine-specific `InstallerCore.psm1` implements the same original-file
transaction used by the Mac adapter. `Locales.generated.h` is derived unchanged
from the shared catalog; it is not a separate language catalog.

The Steam-installed Windows build is **6791993**. All 47 external source tables
match the Mac source byte for byte. Thirty scenes, the font asset and the managed
assembly differ between platforms. The builder starts from Windows originals and
transfers only reviewed changed Unity objects whose original bytes and identities
match across platforms. It reopens every result and verifies Windows metadata,
platform, inventory, every selected object and every unselected object; texture
objects cannot be selected. Logical texts, fonts, licenses and source editorial
receipts are retained without changing their content. The Windows managed assembly
remains original: the Mac's two Unix directory-separator repairs do not apply.

`payload-verification.json` records the per-object results and input fingerprints.
Original Windows source snapshots belong under the canonical project's ignored
`build/` directory, never in the distributable. The resource archives are committed
so later builds do not need another game installation or the snapshot.

```sh
./installer/Windows/Scripts/build-app.sh
```

The compiler and resource compiler are the same existing MinGW tools as the base.
The output is `dist/helltaker-localization-installer-0.1.0-windows/`. Players extract
the ZIP and open the EXE with its Resources folder beside it. The executable is
x64; Windows 11 ARM64 uses its built-in x64 emulation. Code signing is not provided.
The size gate is 100 MB. Existing output directories are never overwritten.

Owned state uses SHA-256, staged original backups, immutable versioned archive
sets, an exclusive FileStream lock, a complete prior snapshot and a journal
written before any active resource replacement. Each individual file replacement
is atomic; the 79 replacements are not one filesystem transaction. Ordinary errors
attempt verified rollback. Restart recovery checks all files against old/new
fingerprints before writing anything and preserves external edits on rejection.
Windows file IO uses extended paths to handle deep backup directories without
changing Windows settings. All paths still reject traversal and reparse points.
The checked writer also extracts ZIP members, because the framework ZIP helper
rejects extended destinations in Windows PowerShell's legacy compatibility mode.
A small in-memory C# bridge preserves the genuinely null backup argument required
by atomic `File.Replace`; the PowerShell string binder otherwise passes an empty
path. Regression: a deep fixture must install, switch, recover and restore without
shortening its paths, while a junction and a correctly hashed traversal ZIP reject.
The extended-path syntax is documented in [Microsoft's path-normalization
notes](https://learn.microsoft.com/en-us/dotnet/framework/migration-guide/mitigation-path-normalization);
the actual Windows PowerShell probes and regression suite establish this adapter's
behavior.

`Tests/test-core.ps1` passed all 11 tests on disposable Windows folders without
executing a game binary. Delivered-package tests also passed Steam discovery,
explicit folder selection, the native PowerShell worker entry point, every
language switch, persisted selection and English restoration against a copied
original snapshot. A separate read-only smoke test started the actual x64 EXE
minimized on Windows 11 ARM64, verified its window and completed worker, stopped
only that test-created process after its child exited, and rehashed all 82 files
in the installed game. No installed file changed and Helltaker was not launched.
These checks do not certify UI appearance or the game's renderer. Final in-game
acceptance remains pending. Verification receipts sit beside this README.

## Source-only rebuild

Packaging the retained Windows packs requires Python 3's standard library and the
declared MinGW/ImageMagick tools. `HELLTAKER_PYTHON` can select the interpreter;
an old `.venv-localization` directory is not a packaging prerequisite. Regenerating
Unity object deltas still requires the pinned packages in `requirements-native.lock`.
