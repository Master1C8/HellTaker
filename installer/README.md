# Helltaker localization installer

Universal macOS 14+ installer for the existing Helltaker + Examtaker Steam build
6791993 payloads. Opening starts discovery, then the player selects an active
language. One install stores all 30 packs. The original game has no supported
native selector for this package, so selection is persisted by the installer.
English restores the exact originals. Success offers a Steam launch button;
installation never launches or terminates the game.

The corresponding [Windows installer](Windows/README.md) uses Windows-native
assets and the same all-language selection and restoration flow. Its separate
distributable is under `dist/helltaker-localization-installer-0.1.0-windows/`.

The October 25 UI correction is packaged under
`dist/helltaker-localization-installer-0.1.0-ui-correction-macos/` and
`dist/helltaker-localization-installer-0.1.0-ui-correction-windows/`.
Both installers and bundled player guides omit the rejected internal status
label. Their verification receipts bind the corrected ZIP hashes and confirm
that every bundled resource is byte-identical to the previous platform package.
Build either platform with `HELLTAKER_RELEASE_OUTPUT` set to a new absolute
directory to preserve existing releases. These builds add no native UI or
game-runtime check.

The translations retain their **draft** classification. Existing text/editorial
receipts are preserved inside each pack. This installer adds no runtime acceptance
or Windows compatibility claim. It changes no authored wording, font bytes or
texture artwork. No translation generation, network, account or API key is needed.

The application is adapted from the canonical
`/Users/antonkrutov/Desktop/StardewTranslationInstaller` at revision
`84441ee086e56aee619cbd52257e6584b1d68be2`. That project is read-only for this task.

| Base component | Helltaker adaptation |
| --- | --- |
| SwiftUI `InstallerApp.swift` | Same fixed window, status, progress, retry/folder controls and launch action; adds the game-required locale picker. |
| `AppState.swift` | Same discovery → install → success/error flow; local archive installation replaces SMAPI dependency setup. |
| `InstallerCore` discovery | Reuses Steam `libraryfolders.vdf` discovery; validates Helltaker's native app and pinned build files. |
| Ownership and safe replacement | The engine adapter backs up and journals the 79 original game files instead of replacing an owned Stardew mod directory. |
| Universal build/sign/package | Same separate arm64/x86_64 builds, `lipo`, app resources and codesigning; no Stardew runtime or payload is bundled. |
| Branding | Helltaker name, Steam app ID 1289310, and the installed game's PlayerIcon. |

`payload-provenance.json` pins the existing archives. Japanese uses the corrected
2026-10-25-002 archive; Vietnamese uses 2026-10-25-003. All others use the pinned
2026-10-24 delivery. Packs retain logical texts, metadata and font licenses.
`Resources/PackageConfig.json` is a derived adapter manifest, not a new language
catalog; labels/codes come unchanged from the shared catalog snapshot.
Builds verify the committed archives directly, so they do not depend on the older
generated `dist` directories. Regenerating the resource set uses the pinned input
receipts; the corrected Japanese/Vietnamese candidate bindings use those receipts
and the actual member hashes, not a superseded archive summary field.

Run from the canonical Helltaker checkout:

```sh
./installer/Scripts/test.sh
./installer/Scripts/build-app.sh
```

Build output is `dist/helltaker-localization-installer-0.1.0/`. The script refuses
an existing release directory. Developer builds use the selected Apple toolchain;
players require no developer dependencies. The app is ad-hoc signed, not notarized.
Do not open it for inspection: use the core tests and packaged-resource checks.

The game folder's `.vnrevival-helltaker-installer` contains immutable originals,
versioned complete compressed language sets, `state.json` (siteLocale and runtimeCode),
and rollback data. A process-wide exclusive file lock prevents concurrent writers.
Every original/active file is checked before replacement; paths reject symlinks.
Unsupported game builds, foreign state folders, changed files, damaged archives
and corrupt backups fail without overwriting unknown data. Saves and preferences
are outside the write inventory.

Archive-set directories are addressed by the sorted locale/archive fingerprints.
An update stages and verifies the complete new set before publishing its directory;
older sets and original backups remain intact. An interrupted set copy changes no
active game files. Unknown or altered archives in an existing set are rejected.
macOS temporary-folder aliases are resolved with POSIX `realpath` before staging;
Foundation URL normalization is avoided because it reintroduces `/var` on this
system. Regression: real system-temporary fixtures must install successfully while
an otherwise identical game-file symlink still rejects before state creation.
Symlinks within game, state and pack paths remain forbidden.

Each resource write uses atomic file replacement. The 79 writes are **not one
filesystem transaction**: a journal and complete prior snapshot precede them.
Ordinary failures attempt verified rollback; a terminated process leaves the
journal for the next install to recover. Recovery verifies every file against the
old/new states before writing anything. External edits block recovery and retain
the evidence/backups. Do not launch while recovery is pending.

Tests exercise the engine adapter on disposable game folders. They replace the
live-game process guard with controlled values and simulate interruption between
writes. They do not execute Unity or prove the real process guard, UI rendering,
or final game behavior. Delivered-package tests separately exercise real archive
extraction, all 79 resources and persistence for all 30 locales. Any runtime checks
not performed remain not-run in the verification receipt.
