# Helltaker localization

Current owner scope (2026-10-24): translate all visible text, including menus and
settings, for all 30 non-English catalog locales. Preserve every original texture.
Draft translation and static builds are authorized with native acceptance pending;
do not launch or activate the game. Earlier dialogue-only evidence below applies
only to its pinned subset, not to the newly included interface surfaces.

Current authoring coverage is 29,070 of 29,070 required text occurrences,
bound in `evidence/all-locales-static-inventory-2026-10-24-022.json`.
Complete 969-occurrence author drafts exist for `ru`, `id`, `zh`, `es`,
`es-419`, `pt-BR`, `it`, `nl`, `pl`, `cs`, `ro`, `hu`, `tr`, `he`, `fr`, `de`, `ja`, `ko`, `zh-TW`, `th`, `vi`, `uk`, `ar`, `fa`, `hi`, `fil`, `el`, `bg`, `sr` and `sw`.
Independent review, full resource
composition and native acceptance remain separate pending gates.
The all-locale build receipt is `evidence/all-locales-draft-build-verification-2026-10-24.json`.
It compares current table payloads to authored targets and binds native serialization
receipts to unchanged inputs. Russian full-scope author coverage is now reconciled from verified 516-ID dialogue
evidence and 453 actual UI reads. The new 757-ID independent closure retains all 238
prior pending IDs. Complete draft coverage does not establish editorial acceptance.
When producing a locale receipt, verify its declared locale and exact locale-specific
glossary/input paths against the actual table/native artifact locale as well as hashes.
Regression: a copied `sr` receipt used for `sw` must fail even if every Serbian hash is
internally valid. Regenerate the receipt from the verified Swahili artifacts before commit.

The current independent-review queue is `evidence/independent-review-queue-2026-10-24-001.json`:
all 30 pinned closures, 24,458 pending review occurrences. Twenty earlier generator
bindings were refreshed using the current command; old immutable files remain. All
20 ID/component/review-row sets are byte-identical, with only empty native/Credits
context fields added. See `evidence/all-locales-review-closure-refresh-2026-10-24.json`.
After a closure-generator change, regenerate dependent sets into new directories,
compare exact IDs/components and input hashes, then update the queue. Regression:
old generator hashes must not silently pass as current evidence merely because the
pending counts match; retain prior evidence and account for every added/removed ID.

Full-text font preflight: `evidence/full-text-font-coverage-2026-10-24-001.json`
and its `full-text-font-coverage-check-2026-10-24-001.json` receipt bind all current
corpora to actual font consumers. Fifteen locales need no added cmap codepoints;
15 need font extensions. Vietnamese is complete in body font 358 but misses four
characters in display font 359. This is cmap/space coverage, not glyph-shape,
shaping, wrapping, fallback or native acceptance. The three unbound external IDs
remain explicitly listed with their source review references.

Reproduce without launching or writing to the game:

```sh
.venv-localization/bin/python -m tools.inventory_full_text_font_coverage --data-root "/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data" --output evidence/full-text-font-coverage-NEW.json
```

The recipe distinguishes 728 UI.Text objects from seven TextMesh objects. Read
TextMesh size/style/characterSize from verified original scenes; do not infer UI
rectangles or discard those renderers. Regression: a body-only Vietnamese check
passes while the full-role inventory must still report its four display-font gaps.

Full-text original-font layout planning now covers those 15 locales:
`evidence/full-text-original-font-layout-2026-10-24-001.json` binds every locale plan
and the actual Python/HarfBuzz/ICU environment. Thirteen locales fit all 402 body
blocks in the existing 960x120/two-line model. Filipino has two rejected blocks and
Swahili one; all remain explicit unresolved cases with complete source/target rows.
No wording was changed or omitted. The other 1,634 consumer occurrences per locale
(including all 735 native initial fields) are measurements only, without UI-visible
budget, synthetic-bold or 3D screen-fit acceptance.

Use the project interpreter, whose lock now includes `uharfbuzz==0.57.0` (linked
HarfBuzz 15.0.0). The shaping helper adds explicit Latin mappings for `id`, `fil`
and `sw`; existing locale mappings are unchanged. Twelve shaping/layout regression
tests passed. Reproduce one plan with a new output path:

```sh
.venv-localization/bin/python -m tools.plan_full_text_original_fonts --locale sw --data-root "/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data" --coverage evidence/full-text-font-coverage-2026-10-24-001.json --output evidence/sw/full-text-original-font-layout-NEW.json
```

A complete-record overflow must remain rejected; do not drop a source line, shorten
meaning or infer native readability from model fitting. Adjudicate a complete
correction batch per affected locale, then rebuild only its invalidated dependencies.

Japanese now has complete 969-occurrence author coverage and verified static
table/native-UI builds. Seven bounded semantic groups produced eight corrections;
the 927-row independent closure remains pending, as do full CJK fonts/layout
and native acceptance. All 30 locale drafts are now complete; font/layout composition and acceptance remain pending.

Korean has complete 969-occurrence author coverage and verified static table and
native-UI drafts. Three semantic corrections preserve exact tenfold repetition,
gamer/geek meaning and hand-claw reference. The 752-row independent closure and
full Korean CJK fonts/layout/native acceptance remain pending.

Traditional Chinese now covers all 969 visible text occurrences with verified
static table and native-UI drafts. Eight author corrections include actual-scene
male addressee bindings, knife depth, sexual meaning and fate. Independent review
of the 809-row closure, full TC CJK resources and native acceptance remain pending.
Names retain the approved Latin spelling; wording was authored directly from English.

Thai has complete 969-occurrence author coverage, nine semantic corrections and
verified static table/native-UI drafts. The 883-row independent closure remains
pending. Its bounded prior dialogue sample does not establish full-corpus shaping,
mark stacking, dictionary word breaks, all menu font roles or native acceptance.

Vietnamese has complete 969-occurrence author coverage and verified static table
and native-UI drafts. All logical wording is NFC; nine semantic corrections cover
referents, group inclusion, participant count and grammar. The 877-row independent
closure and full glyph/diacritic/font-role/layout/native acceptance remain pending.

Ukrainian has complete 969-occurrence author coverage, five semantic corrections
and verified static table/native-UI drafts. The 748-row independent closure and
full Ukrainian glyph/font-role/layout/native acceptance remain pending.

Arabic has complete 969-occurrence author coverage, 16 semantic corrections
and verified static table/native-UI drafts. The 952-row independent closure
remains pending, as do full joining/diacritic, Latin-name/numeric bidi, font-role,
layout and native acceptance. Logical wording uses no manual visual reversal or
bidi control characters; the two initial Latin leet labels have explicit adaptations.

Persian has complete 969-occurrence author coverage, 14 semantic corrections
and verified static table/native-UI drafts. The 941-row independent closure and
full Persian ZWNJ/joining/diacritic, Latin-name/numeric bidi, font-role, layout and
native acceptance remain pending. Source ASCII quantities remain exact; prior
sample evidence applies only to its pinned strings and resources.

Hindi has complete 969-occurrence author coverage, 16 semantic corrections and
verified static table/native-UI drafts. The 935-row independent closure remains
pending, as do full Devanagari prebase-vowel/conjunct/nukta/mark coverage, every
font role, wrapping and native acceptance. Prior sample evidence proves only its
pinned strings/resources; source ASCII quantities remain exact.

Filipino has complete 969-occurrence author coverage, 25 semantic corrections
and verified static table/native-UI drafts. The 945-row independent closure and
full Filipino glyph/diacritic/font-role, assembled-block layout, wrapping and
native acceptance remain pending. Shared Latin short/dense samples do not establish
Filipino acceptance; the known dense-block truncation remains a layout regression.

Greek has complete 969-occurrence author coverage, 13 semantic corrections and
verified static table/native-UI drafts. All authored values are already NFC.
The 959-row independent closure and full Greek capital/lowercase/tonos/diaeresis,
actual face/style, font-role, assembled wrapping and native acceptance remain
pending; prior alphabet evidence is limited to its pinned strings/resources.

Bulgarian has complete 969-occurrence author coverage, 8 semantic corrections and
verified static table/native-UI drafts. All authored values are already NFC.
The 851-row independent closure and full Cyrillic/grave-i/local-form (locl),
font-role, assembled wrapping and native acceptance remain pending. Prior Bulgarian
opening evidence covers body only, without Bulgarian continuation; display-role
coverage is static only. Both native 4/3 letter jokes retain their source digits.

Serbian has complete 969-occurrence author coverage, 6 semantic corrections and
verified static table/native-UI drafts. All authored values are already NFC.
The 840-row independent closure and full Serbian Cyrillic/local-form (locl),
font-role, assembled wrapping and native acceptance remain pending. Prior Serbian
opening evidence covers body pairs only, without Serbian continuation; display-role
coverage is static only. Initial 4/A remains in РЕСТ4РТ and cosmetic 3/E moves to
САВ3Т in ЖИВОТНИ САВ3Т, preserving both source digits and control prompts.

Swahili has complete 969-occurrence author coverage, 24 semantic corrections and
verified static table/native-UI drafts. All authored values are already NFC.
The 966-row independent closure and full Swahili glyph/font-role, assembled
wrapping and native acceptance remain pending. Shared Latin short samples do not
establish Swahili acceptance; dense-block truncation is a known layout regression.
Initial 4NZA UPYA retains 4/A; USHAURI WA M4ISHA explicitly adapts 3/E to 4/A,
preserving the cosmetic letter-digit effect without adding a gameplay quantity.

The full-text closure selector now handles serialized `Credits` components and
direct `m_Text` fields as well as dialogue nodes. Credit corrections retain the
complete scene/table block, including unchanged contributor rows; component indices
are checked against exact source bindings. Scalar context must exist in the shared
initial inventory. Unknown topology still rejects before creating output.
Regression: correcting both Game-by labels must retain all 21 credit components
and author names across the three scenes; a music-label correction binds all 30
initial fields. Invalid credit indices and unknown consumers reject after matching
positive controls. The focused suite passed 15 tests; see
`evidence/uk/cycle-001/consumer-topology-repair.json`. Old immutable closures remain
pinned; new cycles bind the repaired selector.

The Russian initial-UI draft covers all 404 display occurrences and preserves all
331 protected fields. Compile it with `python3 tools/compile_initial_wording.py
--locale ru --input translations/ru/initial-wording.json --output
translations/ru/initial-translation.json`. The existing native builder produces
`build/ru-initial-ui-draft-001`; its bound serialization receipt is
`evidence/ru/initial-ui-draft-001.json`. It remains separate from the dialogue
candidate and needs font/resource composition, independent review and native
acceptance before delivery. No texture or installed game file was modified.

The Indonesian author draft now covers all 565 external visible rows and all 404
initial display fields. Its separate static components are
`build/id-full-text-draft-001` and `build/id-initial-ui-draft-001`. The latter
rebuilds byte-for-byte across all 30 scene files. The full 969-occurrence author
review is in `evidence/id/cycle-001/semantic-review.json`; its immutable 669-row
dependency closure awaits independent review. Final wrapping/font composition,
combined packaging and native acceptance remain pending. Generate full-text
closures with `python3 -m tools.build_full_text_audit_closure`, supplying the
explicit locale, cycle and a new output directory. The first all-locale snapshot is
retained in `evidence/all-locales-static-inventory-2026-10-24.json`.

The Simplified Chinese draft also covers all 969 visible text occurrences. Its
components are `build/zh-full-text-draft-001` and
`build/zh-initial-ui-draft-001`; both remain drafts without final CJK font/layout
composition or native acceptance. Recompute all-locale structural coverage with
`python3 -m tools.inventory_text_progress --output evidence/<new-receipt>.json`.

The Spanish full-text draft now covers 969 occurrences in
`build/es-full-text-draft-001` and `build/es-initial-ui-draft-001`. Its prior
516 dialogue translations are unchanged. The expanded author review binds that
complete prior review to an archived target snapshot and covers 453 new menu,
credit and initial UI occurrences. The 823-row independent closure in
`evidence/es/full-text-cycle-001/closure` preserves all 370 previously pending
dialogue review IDs. Review reuse requires matching source, glossary, reviewed
wording and every old closure dependency; changed baseline wording is rejected.
Font/layout composition, combined packaging and runtime acceptance remain pending.

Latin American Spanish, Brazilian Portuguese and Italian now have the same
969-occurrence full-text draft coverage, each under `translations/<locale>` with
separate `build/<locale>-full-text-draft-001` and
`build/<locale>-initial-ui-draft-001` components. Their expanded author reviews
reuse 516 unchanged dialogue rows and review 453 new UI occurrences per locale.
The respective pending independent closures contain 658, 757 and 643 rows;
none is an independent acceptance. Their coverage snapshot is retained in
`evidence/all-locales-static-inventory-2026-10-24-004.json`.

Dutch, Polish and Czech now have the same full-text draft components under
`translations/<locale>` and `build/<locale>-{full-text,initial-ui}-draft-001`.
Their pending independent closures contain 781, 787 and 719 rows, preserving
all prior dialogue review obligations. Czech uses the approved natural
`RADA DO ŽIVOTA` in the initial life-advice placeholder: its target-bound leet
adaptation is explicit because that phrase contains no E to replace with 3.
This exception preserves every control and protected value.

Romanian, Hungarian and Turkish have the same full-text draft components.
Their expanded author reviews each reuse 516 unchanged dialogue rows and
cover 453 new UI occurrences. Pending independent closures contain 692, 782
and 819 rows. Hungarian chapter labels use `I. fejezet` numbering; Turkish
labels preserve local dotted/dotless I spelling and the original Roman markers.
All three native UI drafts pass field readback and exact unselected-object
comparison; this does not establish final font/layout composition or runtime fit.

The Hebrew full-text draft has the same 969-occurrence coverage, with separate
`build/he-full-text-draft-001` and `build/he-initial-ui-draft-001` components.
Its expanded author review reuses the exact prior 516-row artifact and reviews
453 new UI occurrences. The 809-row independent closure preserves all 356
previously pending IDs from `closure-v2`. Logical Hebrew serialization is not
bidi shaping, font/layout composition or native acceptance.

Older semantic reports can bind `finalInputs` and the full pre-correction rows
instead of repeating every reviewed ID. Reuse requires their exact final target,
an archived wording snapshot, complete source coverage, every recorded correction
and the identified closure version. The generator rejects resealed reports with
a different final artifact or an incomplete correction count. Preserve the old
reports and closures; do not relabel their author reviews as independent.

French and German have complete full-text drafts and verified static table and
initial-UI components. Each reuses its original 516-row review through an exact
one-row resource-fit continuation. The original target bytes are archived from
their verified Git versions. The generator checks every intermediate source and
target row, correction, predecessor report and dependency before accepting that
chain. Both pending closure sets survive: 275 French and 403 German dialogue
IDs, expanded to 728 and 856 rows with the newly included UI. Omitting the
continuation or resealing an inconsistent delta report fails before output creation.

Protected quantities and Roman chapter markers may adjoin CJK prose without
invented spaces (`实验体67`, `第II章`). They retain exact values and order; input
brackets and full links remain protected. The two initial Latin leet placeholders
can use an explicit, reviewed target-bound adaptation when their letter joke has
no natural counterpart. Such a decision never permits changing controls, counters
or another field's classification.

The current Russian dialogue component is `build/ru-dialogue-native-002`, with
updated recipe bindings and all 76 payload files byte-identical to `001`. Its
artifact tests use that component by default; set
`HELLTAKER_CYRILLIC_TEST_CANDIDATE` to test another explicit candidate. A stale
layout dependency is a rejected artifact, even if its old payload was valid.
Retain the old version, rebuild through the owning recipe, and compare actual
payload bytes before reusing any earlier runtime observations.

An offline text adapter for the installed Steam English tables from build **6791993**. It exports stable line IDs, validates authored translations, builds native UTF-16 resources, selects a language pack, and restores the exact original files. The game itself is not launched by any command.

The adapter covers both the main game (`local/`) and Examtaker (`localHM/`): **47 files, 586 physical lines, 565 visible-text records and 21 preserved records**. It does not pretend that glossary translations are translated game dialogue.

## Commands

Python 3.9 or newer; standard library only. Run commands from this project directory.

```sh
python3 -m helltaker_localization locales
python3 -m helltaker_localization extract --game-root "/path/to/Helltaker"
python3 -m helltaker_localization template --locale ru --output translation-ru.json
```

`extract` reads the installed source without changing it and pins its hashes in `resources/source.json`. It refuses a modified source, another table set, or overwriting an existing export. A macOS `.app` or Windows `.exe` path may be supplied instead of its containing Steam directory. The shortcut app in the user’s Applications folder is not the actual resource directory.

The authoring template contains English source values and is explicitly marked **not translated**. Its keys are positional stable IDs such as `local/1.json:L0008`; neither keys nor line positions may change. Write each translation directly from English and the reviewed locale glossary. Each translation record retains its `sourceSha256` and receives its authored `text`. Explain deliberately unchanged visible strings using `unchangedReason`. Only after the project’s editorial gate is satisfied, set the authoring document’s status to `editor-reviewed`.

```sh
python3 -m helltaker_localization build --locale ru --input translation-ru.json --output build/ru
python3 -m helltaker_localization verify build/ru
```

The status field is an editorial declaration, not an automated proof of translation quality. The adapter proves structure, source binding and exact protected values. It rejects incomplete or stale translations, blanked visible lines, inserted physical newlines, changed control prompts/URLs/numbers, changed chapter numerals, new rich-text tags and changed credit attribution. Blank rows, separator rows, BOM and original newline conventions survive exactly.

### Language selection and restoration

Close the game before selection: the game caches menu arrays at startup. Selection takes effect on the next game start; there is no unsupported promise of changing the running game’s language.

```sh
python3 -m helltaker_localization select --game-root "/path/to/Helltaker" --pack build/ru
python3 -m helltaker_localization status --game-root "/path/to/Helltaker"
python3 -m helltaker_localization restore --game-root "/path/to/Helltaker"
```

`select` is the explicit installation command. It backs up the original 47 files once, verifies every payload, and changes only those tables. Switching to another pack keeps the same original backup. It preserves other game files, code, fonts and saves. It refuses to overwrite files modified by another tool. The backup/journal lives in `.vnrevival-helltaker` inside the selected game directory.

An interrupted multi-file update is recorded before any table replacement. `recover` restores the previous active language, not an arbitrary original or guessed state. A normal write failure also attempts this verified rollback. A partially created initial backup can resume while the game tables remain original. If an external change or corrupt backup is found, recovery stops rather than overwriting that change.

```sh
python3 -m helltaker_localization recover --game-root "/path/to/Helltaker"
```

The journal is process-interruption recovery, not a substitute for filesystem or hardware backups. No Steam process is killed and no player preferences, achievements or saves are touched. Start the actual game with its Steam installation directory as the working directory: `Manager.Awake` uses `Directory.GetCurrentDirectory`, not the app bundle location.

## What has been verified

- The real managed assembly was inspected without executing the game: `Manager.Awake` and `GoalSprite.Start` load external tables using `File.ReadAllLines`; menu/dialogue consumers index the resulting arrays.
- `GoalSprite` supplies selected lines and a possible engine-added newline to legacy `UnityEngine.UI.Text`. Speaker headers and choice labels are display text, while indices and branching fields stay in serialized scene data.
- An English no-op pack preserves every source file byte for byte.
- Synthetic packs exist for all 31 exact shared site locale codes. Their UTF-16 encoding, row positions and protected values were built and read back.
- Automated tests exercise switching, restoration, interrupted initialization, rollback after partial writes, recovery after interruption, external changes, corrupt backups, symlinks, malformed inputs and the real command-line flow, all in isolated game-table fixtures.

## Rendering boundary

This is a working **text-resource and language-selection mechanism**, not a finished localized game or font patch. The game has not been launched or installed into during development. No real in-game glyph coverage, wrapping, complex shaping, bidi, clipping or dialogue progression has been certified. Windows execution is not tested; the static engine investigation used the macOS installation. Python’s Windows locking branch is implemented but not exercised on this Mac.

`evidence/feasibility-matrix.json` records all 31 locales separately. Arabic/Persian require joining and bidi; Hebrew requires bidi and marks; Hindi requires Devanagari shaping; Thai requires mark placement and appropriate line breaking; CJK/Hangul require their glyph sets. Cyrillic, Latin diacritics and Vietnamese combining marks also need real renderer checks. Replacing a font alone is not asserted to solve these requirements. Logical Unicode remains distinct from any future shaped display representation.

Before mass game-text work, run the actual renderer probes in an authorized isolated game copy and implement the concrete font/shaping adapter required by the results. The narrow, separately requested glossary translations remain reusable linguistic artifacts.

## Development checks

```sh
python3 -m unittest discover -s tests -v
python3 -m helltaker_localization build --locale en --kind identity --output build/identity-en-new
PYTHONPATH=. python3 tools/build_script_probes.py
```

Probe outputs must not already exist. A synthetic pack is marked `probe`; selecting it requires `--allow-probe` and is intended for an isolated lab copy. Samples are character/number probes, not translated game dialogue. `tools/sync_site_locale_catalog.py` exports the unchanged shared SiteForMods catalog into `shared/site-locales.json`; the game has no separate language catalog.

`tools/engine-inspector.csproj` is an optional .NET 8 metadata/IL inspector used for investigation. It reads the assembly as a PE file and never loads or executes game types. The Python adapter has no .NET dependency. Raw inspection evidence is under `evidence/engine/`; original assembly SHA-256 is `19da36048bcae55786e097ad2901ed4cab1937a9268628095218bfb9733819f7`.

Nothing here publishes to VN Revival, changes site visibility, deploys the site or creates a finished release. Current project state and the remaining glossary queue are recorded in `CHECKPOINT.json`.

## Glossary deliveries

The English source glossary has 72 entries. All 30 non-source site locales are in `data/games/helltaker/locales/`, with the canonical translation-layer shape in `glossary-translations.json`. Each locale preserves all source IDs/order, includes directly authored terms and meanings, and has two complete author self-review layers recorded under `review/locales/`. These are not independent reviews. The owner approved preserving meaningful character names as names, either retained or transcribed, across all locales. Source wording remains unchanged. Nothing was published or written to the SiteForMods checkout.

## Russian external-table draft

The Russian draft covers all **565 visible records** in the 47 external tables,
including Examtaker. `translations/ru/wording.json` contains directly authored
wording; `translation.json` binds it to every source ID/hash. Compile and inspect:

```sh
PYTHONPATH=. python3 tools/compile_translation.py --locale ru --input translations/ru/wording.json --output translations/ru/translation.json
python3 -m helltaker_localization build --locale ru --kind draft --input translations/ru/translation.json --output build/ru-draft-new
python3 -m helltaker_localization verify build/ru-draft-new
```

`draft` packages require complete visible-ID coverage and all structural protections,
but **cannot be selected into a game**. They do not meet the `editor-reviewed`
release gate. A full author semantic read and correction delta are recorded under
`evidence/ru/`; independent review is pending. Existing `probe` behavior is unchanged.
The numeric comparison now preserves display ordinal values while allowing their
linguistic suffix to change (`6th` → `6-й`); complete URLs and input brackets remain exact.

This is a table-text draft, not a complete localized game. Embedded UI/image inventory,
serialized route/special-scene validation, font integration, real rendering/progression
and independent editorial acceptance remain pending. Three embedded SFNT fonts were
found: Crimson Pro Medium, Amiri and Segment7. Their Unicode maps contain none of the
66 Russian letters; actual bindings and OS fallback are unverified. The dependency
download failed because package-host DNS/network access is unavailable. A bounded
read-only-isolation preflight (`sandbox-exec` with `/usr/bin/true`, not the game) failed
with `sandbox_apply: Operation not permitted`; no protected runtime session was started.
No installed game files or saves were changed.

The draft special-scene registry was reconciled after initial drafting and explicitly
does **not** claim that the pretranslation source/feasibility gates had passed.
Keep those gates open before turning this draft into a release.

## Russian runtime preview (2026-10-22)

The existing `build/Helltaker-Russian-Preview.app` now launches the unchanged
game executable from `build/ru-runtime/helltaker_osx.app`, with the verified draft
Russian `local/` and `localHM/` tables beside that app. Keep this directory together.
The installed Steam game is unchanged. If the Unity configuration dialog appears,
press **Play!**.

The previous wrapper was redirected by `SteamAPI.RestartAppIfNecessary` to the
installed English version. The isolated copy now has `steam_appid.txt` containing
the actual app ID `1289310`, using Steam's documented direct development-launch
mechanism. Steam remains available; no Steam library or managed assembly was patched.
This is a local test arrangement, not a redistributable game bundle.

Russian opening text and a subsequent Beelzebub frame were visibly confirmed,
including readable Cyrillic. Actual fallback/font selection was not instrumented.
This limited observation does not certify full-game layout, Examtaker or all
branches. The owner interacted during observation; do not treat it as an automated
progression test or claim that save/preference writes were audited.
See `evidence/ru/launch-fixed.json`. Earlier not-run statements above describe
the original static-development stage; this section records the later runtime check.

## Shared native resource discovery (2026-10-22)

All 30 target locales use the same discovery. `evidence/shared-discovery-report.json`
records current counts, exact evidence and pending acceptance. The new read-only
Unity tools enumerate native objects and initial renderer values, resolve fonts,
export original artwork for review, decode custom scene fields using actual managed
metadata, bind dialogue indices to source lines and verify in-memory serialization.
They never write into the installed or preview game's Data directory.

Dependencies are UnityPy 1.25.4, Pillow and fontTools. The existing interpreter at
`/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python` was reused
without changing that project. The metadata inspector uses the installed .NET 8 SDK
and PE metadata APIs, without executing game assemblies. A dependency download
failed; source discovery did not depend on a successful network installation.

Current native tooling (2026-10-24) uses the project-local
`.venv-localization/bin/python`; the historical cross-project interpreter above
is no longer present. Recreate with `uv venv --python 3.14.6 .venv-localization`
and `uv pip install --python .venv-localization/bin/python -r requirements-native.lock`.
The lock pins UnityPy 1.25.4, fontTools 4.60.2 and all resolved dependencies for
macOS arm64. The local environment is ignored by Git. The restored environment
passed the exact-field replacement tests and real 735-field Traditional Chinese
roundtrip; those checks do not establish rendering or new font-package acceptance.
Regression: removing an unrelated project environment must not require recreating
that project to run Helltaker static native builds.

Example commands (choose new output paths; existing evidence is immutable):

```sh
python tools/inventory_unity_assets.py --data-root /path/to/Data --output evidence/new-inventory
python tools/export_unity_texture_review.py --discovery evidence/new-inventory --output evidence/new-texture-review
python tools/analyze_font_bindings.py --data-root /path/to/Data --output evidence/new-font-bindings.json
python tools/verify_unity_roundtrip.py --data-root /path/to/Data --output evidence/new-roundtrip.json
dotnet /path/to/engine-inspector.dll /path/to/Data/Managed/Assembly-CSharp.dll --fields > evidence/new-game-fields.json
python tools/extract_scene_fields.py --data-root /path/to/Data --metadata evidence/new-game-fields.json --output evidence/new-scenes
python tools/build_scene_contract.py --scenes evidence/new-scenes --output evidence/new-scenes/scene-contract.json
```

The round trip preserved all 45,798 original object payloads and checked identities,
metadata and external references across 63 serialized files. Only 10 rebuilt files
were byte-identical as whole files; this is structural/object preservation evidence,
not a claim that all native files retain their original bytes.

`resources/embedded-text-findings.json` identifies baked wording omitted from the
external-table inventory: success/bad-ending animations, Examtaker phase labels,
the Modeus book cover and portrait/vehicle labels, plus branding and encoded signs.
No localized textures have been produced. All 21 texture overview sheets were
inspected; small/encoded lettering and runtime consumer review remain pending.
Vision OCR failed for every request and provides no text-absence evidence.

All 2,602 custom components were completely decoded. The scene contract retains
799 serialized strings and 439 dialogue elements, including 18 choice panels/37
labels. It records 18 original index/path findings; disabled or locally unvisited
objects are not automatically declared unreachable. Full source acceptance and
real gameplay remain separate from successful parsing. Historical table reviews
are retained as table-scope evidence; they do not cover newly discovered artwork.

The earlier session lacked goal tools. On resuming on 2026-10-22, the actual system
goal was created for all 30 target languages, with Russian first. `CHECKPOINT.json`
remains project state, not the goal mechanism.

### Bounded source-route analysis

`tools/build_scene_contract.py` now records the actual distinction between ordinary
continuations and choice outcomes: for example, 101 restarts an ordinary dialogue
but opens a widget after a choice. Song-offset dispatch applies only to ordinary
continuations. Trigger entry overrides and the `dlcProgress` variant are explicit.

`evidence/scene-fields-v2/scene-contract-v4.json` retains all 18 original findings,
2,602 protected objects and 799 protected strings. Eleven invalid references in
the phase-6 goal lie outside its trigger/continuation closure. That does not prove
global unreachability: widget callbacks, native events and collision conditions
remain separate checks. The other findings concern three hint objects. Exact
evidence and remaining questions are in `source-finding-analysis-v1.json` beside
the contract. No missing source text was invented and no original game file changed.

The 37-test suite passes, including four new route regressions. These exercise
Python analysis and isolated table operations, not Unity gameplay. Full source,
renderer and editorial acceptance remain pending. Git integration is pending. The canonical folder now has a local `main`
repository with the owner-provided author identity; no remote was created.

`tools/inspect_scene_entrypoints.py` supplements that analysis. It verifies all
258 pinned source-file hashes and all decoded custom object payloads before
collecting incoming GoalSprite references and all native animation events:

```sh
python tools/inspect_scene_entrypoints.py --data-root /path/to/Data --scenes evidence/scene-fields-v2 --output evidence/new-entrypoints.json
```

Use the existing UnityPy environment. `entrypoints-v2.json` records 162 clips,
58 events and 31 incoming component references with no unresolved external
reference indices. It does not cover dynamic references or UnityEvents in other
framework components. `entrypoint-review-v1.json` records the bounded conclusions,
native-size laboratory-sign review and a newly identified `secret_VI` path question.

The metadata inspector now qualifies nested types with their enclosing type.
Regression: `secret_V+<Ending>d__17::MoveNext` and
`secret_VI+<Ending>d__17::MoveNext` must remain distinct. The final build has zero
warnings/errors; all 439 methods are retained and the six formerly duplicated
method-name groups are eliminated. New qualified IL evidence is separate from
the historical unqualified output. Do not identify secret-scene coroutines by
their nested short name alone.

### Guarded renderer probe

`evidence/renderer-probe-01/state.json` records a synthetic Arabic opening-screen
probe. The read-only sandbox negative control denied a file write as intended.
UI launch could not read the external sandbox profile; passing the identical
policy inline started the game and initialized Mono, but the UI tool could not
bind its window. No frame or progression was verified, so this establishes
neither Arabic support nor an Arabic rendering defect. The exact task-owned
process was stopped and the prior Russian preview table restored byte-for-byte.
The probe launcher is diagnostic tooling, not a user deliverable. Do not launch
it again without diagnosing the window-registration boundary and preparing a
fresh verified sample/restoration record.


### Recovered native capture and RTL baseline

The configuration dialog appears despite `-show-screen-selector 0`. Capture it
by verified process/window ID, then press only its observed `Play!` AX button.
`tools/probe_start_configuration.swift` checks both the window title and unique
button before acting. `tools/probe_window_inventory.swift` restricts window
metadata to the task-owned PID. This fallback is required because Oculix's
startup cursor-position test fails while cursor positions keep changing; Java
reports both Accessibility and Screen Recording permission granted. Do not
interpret that cursor-test failure as proof of missing permission.

```sh
python3 tools/run_guarded_renderer_probe.py --output evidence/new-probe --capture-backend native-window --start-from-configuration
```

The output directory must be new. The runner refuses an already-running preview,
backs up the exact Russian table, and stops its child process and restores that
table on success or failure. The native path sends no mouse or keyboard events.
The original Steam installation is not the launch target.

`evidence/renderer-probe-04` proves that the earlier process was waiting in the
configuration dialog. `evidence/renderer-probe-05` captures the actual synthetic
Arabic opening at 2× scale. Its letters are visibly disconnected and ordered
incorrectly: RTL feasibility fails. This is diagnostic evidence with window
chrome, not a release screenshot. Progression has not been tested. Preserve
this baseline when testing shaping/layout changes; font coverage alone does
not establish correct rendering. Both runs stopped their owned process and
restored the Russian preview table exactly.

### Arabic shaping feasibility sample

`tools/build_arabic_presentation_probe.py` preserves the logical sample and uses
ICU presentation forms plus bidi ordering. Run 06 rejects that approach: the
embedded Amiri presentation marks have positive advances (for example U+FE76
is 600 font units), so letter joining alone does not preserve mark placement.
The opening renderer is `UnityEngine.UI.Text` (`level0:458`, font object 358),
not TextMesh. Its original Crimson Pro font lacks these Arabic characters.

`tools/build_arabic_cluster_probe.py` instead shapes four complete Arabic words
with HarfBuzz using the embedded Amiri font, then adds their positioned outlines
to a renamed copy of Crimson Pro at a shared baseline. Existing Latin glyphs and
horizontal metrics are retained. Vertical bounds expand to contain the marks;
line layout remains a separate acceptance requirement. The builder verifies
that only font object 358 changed after native asset reserialization and checks
the rebuilt font's cmap and advances. Both source fonts state SIL OFL 1.1 in
their name tables; final redistribution/license packaging is still pending.

Use the existing UnityPy/fontTools/HarfBuzz/python-bidi environment for this
builder. Both builders create new evidence directories and do not write into a
game installation. These are bounded diagnostic recipes, not general release
compilers: wrapping, rich text, additional font roles and corpus coverage remain
open. Preserve the logical text and never send PUA payloads to editorial review
as if they were the authored translation.

Run 07 shows the shaped sample with joined letters and positioned marks. Run 10
also proves a guarded transition to Beelzebub's greeting. The input guard matches
the reviewed English prompt at its calibrated dimensions; its negative test
removes only that prompt at matching dimensions and verifies rejection. Vision
OCR stalled during detector initialization (run 08), so the runner uses this
bounded image guard instead. A match authorizes one targeted Return key pair;
the resulting screenshot is reviewed separately. No whole-game acceptance is
inferred from this one transition.

Temporary table and font updates use per-file atomic replacement, not a
multi-file transaction. Backups are written first. Normal completion and caught
failures restore both expected payloads; unexpected external edits stop automatic
restoration and preserve the backups. A hard process kill can still require
recovery from the recorded backups. Run 11 injects failure after the table write
and before the font write; both original hashes are verified afterward and no
game starts. Runs 07/10 verify the successful write/launch/restore path. The
original installation and restored preview retain all 258 native-file hashes;
all 47 installed original text-table hashes also remain unchanged.

### Script-family baselines and normalization

`tools/build_opening_script_probes.py` reuses the recorded synthetic samples at
the verified opening record without executing the legacy probe builder. It
preserves previous evidence, supports a selected locale list, and can apply NFC
to a render sample while keeping its logical input in the manifest.

`evidence/script-family-review-01.json` links 11 original-font locale samples
and one Vietnamese NFC comparison. These are representative early probes, not
30 accepted locale runs. Russian and NFC Vietnamese also advance to the next
scene. Short Polish, Greek, Chinese and Thai samples show readable glyphs, but
font identity, complete coverage and wrapping remain open. Russian and Greek
visibly use a different fallback style from retained Latin text.

Hindi fails vowel/conjunct shaping. Hebrew and Persian fail directional/shaping
requirements. Japanese and Korean lose the unchanged second-line continuation
prompt despite readable first-line glyphs. Their source rows remain present;
the dialogue renderer has vertical truncation enabled. Do not declare a metric
cause established until the actual font/layout repair is tested. Vietnamese's
decomposed accent failure is resolved by NFC in the same renderer; this does
not establish NFC as a replacement for complex-script shaping.

The translation CLI selects targets by excluding the source locale's code,
not by catalog position. Regression: the catalog starts with `zh`, then `en`;
Chinese and Russian must be accepted and English rejected. Direct invocation
from outside the project must still resolve the project's local package.

### Russian serif font candidate

`tools/build_cyrillic_font_patch.py` extends only the two text-font objects in
`sharedassets0.assets`. It imports missing Cyrillic outlines from a pinned Noto
Serif source, instantiates the original font's weight, and uses a shared baseline
and cap-height scale. The entire Russian alphabet and current draft/glossary
characters are checked. Existing outlines, advances, cmaps, space and vertical
metrics are preserved and verified after saving. Segment7 remains unchanged.

The donor, revision, hashes and full OFL licenses are retained under
`resources/fonts/`. Derived fonts have new family/PostScript names and retain
both copyright notices. Any final package must include those licenses and
notices. The builder does not install fonts globally or write into game files.

Regression: Amiri's original `uni06F6` has stored bounds that ordinary fontTools
bbox recalculation changes, shifting its drawn outline by 134 font units. Keep
existing glyph bounds, calculate new glyph bounds explicitly, update maxp/hhea
limits, and compare every original outline after saving. Pin the source font
modified timestamp so rebuilding identical inputs is byte-deterministic.

`evidence/cyrillic-font-patch-02` is the candidate; `-03` independently reproduces
all 52 output files byte-for-byte. Runtime 01 shows serif Cyrillic in the same
synthetic sample used for the fallback baseline and advances to Beelzebub.
Runtime 02 shows the existing Russian draft opening with both lines visible.
These prove the opening dialogue role only; the second text font, all smaller
UI roles, long lines and Examtaker remain unaccepted. Corpus changes require a
fresh coverage build. The builder does not import donor kerning.

## Consolidated source inventory and texture exclusion

The owner's subsequent instruction is to leave textures unchanged in every
locale. This supersedes earlier texture-production plans. Preserve all 1000
original Texture2D objects and streamed resource files, including English
wording on artwork; these are intentional exclusions, not translated units.
`resources/embedded-text-policy.json` records that decision.

`resources/localization-inventory.json` binds the currently discovered surfaces
to one shared fingerprint for every target locale: 565 external visible rows,
404 initial display fields, 21 protected external rows, 331 protected initial
fields, 177 managed literals and 799 custom component strings. The 969 visible
occurrences include repeated placeholders; they are not unique phrases or
evidence of completed translation. Canonical source wording and exact protected
values remain in the input manifests named and hashed by the inventory.

Reproduce into a new path with:

```sh
python3 tools/assemble_source_inventory.py \
  --game-root '/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker' \
  --output build/localization-inventory-recheck.json
```

The command checks all 47 installed source tables and 258 native files, source
object bindings, managed assembly/IL identity, stable-ID disjointness and texture
coverage. It makes no game writes. Source handoff remains `needs-review`, while
all 18 enumerated original findings now have bounded technical dispositions in
`resources/original-findings-review.json`: five initially inactive references,
eleven dormant phase-six references, and two references neutralized by the
reviewed phase-one repair. The original missing table and invalid indices stay
visible in the inventory. No missing English text is invented and no global
unreachability is claimed. Explicit native repair composition, final source
handoff and full gameplay acceptance remain separate gates.

## Original repair candidates and guarded runtime continuation

The owner requested investigation and repair of original defects before further
translation. Candidate scene/assembly payloads remain outside the game under
`build/phase1-hint-repair-02` and `build/secret-path-repair-01`. Paired Unity
runs verify phase-one startup and its first move, and reproduce/remove the
secret_VI startup file-loading exception. Full gameplay remains unaccepted. See `evidence/scene-fields-v2/original-repair-status.md` for their exact
bounds. The shipped Mono probe reproduces the backslash-path failure with
MONO_IOMAP unset and uses MONO_IOMAP=all as a positive compatibility control.
The paired Unity evidence is separate from this probe; later secret interaction
and complete puzzle progression remain untested.

Native input helpers must advance the main run loop after activation: AppKit
caches NSRunningApplication's time-varying properties until the loop runs.
Sleeping and then checking isActive can reject a successfully activated window.
Keep the bounded wait, active-state check and independent AX foreground PID
check before posting input to the verified game PID. Wait for AppKit and AX
to agree after one activation; neither observation alone permits input. Do not
reactivate repeatedly while waiting, and reject a different foreground PID at
the deadline. Regression: a game starts
inactive, activation succeeds, and the helper refreshes cached state before
checking it; an actual different foreground PID must still prevent input.
Run 08 completed nine guarded actions with matching foreground PIDs and verified
the remaining Russian chapter VII title. All eleven chapter-selection titles
now have visual evidence across runs 05–08; this is not gameplay acceptance.

The guarded runner supports `--enter-selected-chapter`,
`--examtaker-intro-steps 2`, and `--phase1-first-move`. Every added action follows
an inspected reference and verifies the next captured state separately. Native
input helpers are compiled once per run to preserve their execution version.
`--phase1-repair` and `--secret-path-repair` accept the verified candidate build
directories and restore preview assets after the run. The two fault-injection
options exercise failures between native repair writes and after both writes;
they do not launch the game. This is a reversible QA mechanism, not a release
installer or automatic acceptance of untranslated/source-missing content.

Reproduce the bounded phase-six review using `tools/review_phase6_routes.py`
with `--game-root` pointing to the original installation and a fresh `--output`.
It includes all known widget-entry constants conservatively, verifies the actual
main-menu-only chapterNumber mutation, and distinguishes control outcomes from
dialogue node indices. Discovery recipes and their six verified input artifacts
are retained in Git; the source-input recheck reproduced each byte-for-byte.

## Composed draft bundles

`tools/compose_native_bundle.py` combines the existing Russian table draft,
reviewed font candidate and both original repairs without installing anything.
Native layers must use the same original asset and declare exact changed object
IDs. Distinct objects in one scene are merged; overlapping object edits and any
Texture2D mutation are rejected. Every other object remains byte-exact.
The table contract is shared with the ordinary pack verifier, and table text
must match the current authored Russian draft. An older pack differing in two
existing rows was rejected; rebuilding the pack did not author new wording.

The verified draft is `build/ru-composed-draft-01` (50 payload files). The separate
synthetic `build/ru-composed-probe-01` exercises all 404 classified UI fields and
the scene shared with the hint repair (79 payload files). Synthetic input requires
`--allow-probe` and cannot produce a draft-labelled bundle. These are not releases.
Builds stage and verify their complete output before directory publication;
injected failure between writes removes only that build's staging directory.
This does not establish transactional installation or crash recovery.

Run the composer with `--game-root`, `--pack`, `--font-patch`, `--phase1-repair`,
`--secret-path-repair`, and a new `--output` under `build/`. For the synthetic
composition also pass `--initial-patch`, `--initial-target`, and `--allow-probe`.
`--verify <bundle>` checks a delivered bundle against the original installation
and current canonical source, review, glossary and draft inputs. Fixture-backed
tests are in `tests/test_composed_bundle.py`; their original installation and
candidate build inputs must be present. Evidence is retained in
`evidence/composed-bundle-01/`.

Combined-bundle gameplay, native UI translation, independent editorial acceptance
and a release installer remain pending. Existing paired runtime checks establish
the individual original repairs only. New translation remains on hold under the
owner's instruction; all original textures remain protected.

The guarded runner accepts `--composed-bundle build/ru-composed-draft-01` to
temporarily apply all 50 files to the approved preview, including all 47 current
tables. It refuses mixed individual native layers and synthetic UI bundles.
Preparation verifies the original installation, the complete preview baseline,
and every candidate hash; immutable in-memory payloads and on-disk backups bind
the run. It rechecks the baseline before writes and every applied payload before
launch. Cleanup restores unchanged/candidate files but preserves unexpected
external edits and their backups. Partial writes are reversible, not one atomic
multi-file transaction; abrupt termination still requires backup reconciliation.

`--test-failure-after-bundle-writes 49` exercises restoration between real preview
writes without launching. `--initial-screen auto` recognizes exactly one of the
two pinned Russian entry frames before following the main-menu route. It sends
no redundant opening key when already at the introduction and rejects unknown
frames. Regression tests cover both observed entries and unrelated gameplay.
Native window discovery retains task-owned windows on other Spaces and selects
the exact Helltaker title. Input still requires the approved executable path,
activation, the exact AX window title and an independently checked foreground
PID. Configuration startup uses a bounded semantic-window wait. These changes
do not make failed runtime attempts accepted; see the current runtime evidence.

`evidence/composed-runtime-review-01/review.json` reconciles every attempt,
including failures. Run 10 verifies the composed draft through both Examtaker
intro pages, phase-one startup and one right move. Counter, restart label and
player crops match the reviewed repair-only run exactly. All ten run-10 frames
were visually inspected. The original installation and restored preview each
retain all 258 native files and 47 expected tables.

`evidence/composed-runtime-review-02/review.json` adds attempts 13–16. Run 16
verifies the combined draft through chapter IX startup, with 33 moves and no
secret_VI file-loading exception. All nine frames were visually inspected;
counter, chapter numeral and controls match the repair-only run 03 crops exactly.
Fresh task-owned window-ID discovery now has live acceptance on this route.
Later secret/ritual interaction and full puzzle progression remain unverified.

Attempt 13 stopped before launch because the system Python lacked UnityPy;
use the existing localization environment. Attempt 14 had no AppKit registration
or CG window; this intermittent early-startup failure remains unresolved. Attempt
15 reached the menu but correctly withheld input when AX and AppKit disagreed.
Run 16 passed with bounded agreement polling. A successful subsequent launch does
not establish the cause of an earlier startup failure. Preserve helper stderr,
task-PID window observations and a bounded process sample before restoration on
failure. Sampling failure must not prevent cleanup. All launched attempts restored
the 50-file payload, and original/preview native trees and tables were rechecked.

## Shared special-scene source registry

`resources/special-scene-plan.json` records the authored source discovery decisions.
`resources/special-scenes.json` binds its 15 groups to the shared inventory, exact
external/initial field values, complete intersecting dialogue components, ordered
choices/outcomes, original findings and preserved ritual/visual contracts. It is
locale-independent; the old Russian draft registry is historical discovery input,
not proof of a passed pretranslation decision gate.

The groups cover anonymous Subject labels and the 666 joke; sin-chain labels;
romance inversion; skip/menu references; the abyss ritual and narrator reveal;
maid-role callbacks; Justice's name/idioms; service/coffee reversal; gaming double
meaning; angel self-deception; food bargains; blindness/shades; domestic epilogue;
initial UI variants; and recruitment choice consequences. Routine credit/version
and protected rows have separate explicit dispositions. All 586 external physical
IDs and 404 initial display occurrences are accounted for without changing the
translation denominator or treating repeated occurrences as unique phrases.

Rebuild with `python3 tools/build_special_scene_registry.py --output <new-path>`;
verify the canonical artifact with `--verify resources/special-scenes.json`.
`tests/test_special_scene_registry.py` verifies current bindings and rejects a
swapped choice outcome even with a recomputed fingerprint, or an omitted initial
display field. These checks establish binding integrity, not semantic acceptance.

Exact closure bindings alone do not finish the per-case consumer and adaptation
review; the subsequent static acceptance is recorded below. The registry retains
all dormant component nodes and original source findings; it does not infer global
reachability or invent missing source words. Locale decisions must bind actual
reviewed target groups before new ordinary translation. No target wording, game
data, audio or texture was modified while preparing this registry.

`evidence/audio-source-contract-01.json` now binds all 119 AudioClips (including
streamed byte ranges and hashes), 270 AudioSources and 3544 custom clip references
to the original 258-file native manifest. No VideoClip/MovieTexture objects occur
in that manifest. `tools/inspect_audio_contract.py` reproduces this read-only
inspection. Clip names are metadata; no listening review or absence-of-speech claim
is made. Original audio, timing fields and references remain preserved.

The complete `GoalSprite` dialogue coroutine uses fixed UI delays or serialized
animationTime before enabling input/choice. No AudioClip duration or AudioSource
playback cursor is read anywhere in the inspected game assembly. Its only
isPlaying consumer is Manager.SinMuter, which pauses/unpauses machine effects.
Seven shared GoalSprite audio fields select event effects or background tracks;
they are not translated row keys. This establishes the bounded text/audio coupling
contract, not audible playback or full scene runtime acceptance. Four focused tests
accept the current contract and reject introduced duration, completion-state and
missing-input-transition dependencies. The shared special-scene registry now
includes the audio report and verifies its source dependencies.

## Static source handoff

`resources/source-handoff.json` accepts the exact supported macOS source scope,
with all source/evidence hashes pinned. It supersedes intermediate discovery
`needs-review` envelopes only for static source/consumer acceptance. Shared renderer
feasibility, actual locale special-scene decisions, independent editorial review,
resources, packaging and runtime still have their own unmet gates. This is not a
translation-entry or release acceptance receipt.

Revalidate it against the original installation with
`python3 tools/verify_source_handoff.py --game-root <original-game-root>`.
This checks the receipt's pinned evidence, rebuilds and compares the inventory,
verifies the special-scene registry and regenerates the exact consumer report.
It reports source acceptance separately from translation-entry and runtime status.

`tools/review_scene_consumers.py` reproduces the static consumer report for all
60 GoalSprite components, 439 nodes, 37 choice options and 404 initial display
fields. It checks the choice sentinel and label/button/outcome cardinality,
retains the complete local graph closure and binds reviewed methods. All 37
source choices were read alongside their reachable local responses and terminal
controls. The registry's 15 groups reuse this common contract. Three focused tests
cover the real misleading-option examples, shared-label identities, a cyclic
graph with a reachable terminal, and rejection of an invalid target.

Control labels in the older scene export are symbolic: the consumer report gives
the actual scene argument. Ordinary 101 loads scene 1, 102 loads scene 0, 104
advances one scene, 105 loads scene 19, and 666 reloads the current scene. Choice
101 instead opens the serialized widget. `KILL THEM BOTH` reaches Pandemonica's
advice and closes the dialogue; the separate self-kill option reaches death and
reloads. The two chocolate-pancake labels remain distinct IDs with one destination.

The original source installation was rechecked and its consolidated inventory
rebuilt byte-for-byte. All seven native TextMesh initial values were checked and
are already retained as protected numeric fields. No source rows, translation
wording, textures, audio or original game files were changed for this handoff.

## Shared Cyrillic feasibility samples

`tools/build_cyrillic_feasibility_probe.py --locale uk --output <new-directory>`
builds an explicit-locale diagnostic for `ru`, `uk`, `bg` or `sr`. It reuses the
verified outline-extension recipe and pinned Noto Serif donor, adding 88 Cyrillic
glyphs to font objects 358 and 359 while preserving original glyphs and metrics.
These samples are not target translations or final corpus fonts. The accepted
Russian draft candidate remains separate and unchanged.

`evidence/cyrillic-feasibility-review-01/review.json` binds three byte-identical
font builds, four isolated runs and five reviewed frames. Ukrainian letter pairs
and mixed Latin controls render and advance to the original English introduction.
Bulgarian and Serbian pairs have opening-frame evidence only. Body font 358 is
observed; added glyphs in display font 359 remain statically checked only.
Dense text, small UI, wrapping, locale-specific shaping and full corpus coverage
remain pending. The shared `evidence/feasibility-matrix.json` records these bounds
alongside earlier Russian and Arabic runtime evidence.

The Ukrainian opening guard matches both the script sample and the control line.
Its regression rejects a Russian opening and a missing script line even when the
Latin control line is retained. Six opening-guard tests pass. All runtime swaps
were restored; original and preview native trees and tables were checked afterward.

## Greek and Latin diacritic role probes

`tools/build_alphabet_feasibility_probe.py --locale vi --normalization NFC
--output <new-directory>` prepares diagnostic pairs for `vi`, `ro` or `el` in
the actual header and body fields. The original English opening is retained, so
the established English guard can advance into the sample. These are synthetic
font tests, not translated game content. Original Crimson Pro lacks the Greek
sample coverage; Amiri also lacks selected Vietnamese and Romanian characters.
The candidate adds 53 and 74 glyphs respectively while preserving existing
outlines and metrics. The extension helper now accepts explicit ranges; its
default remains Cyrillic-only and produces the same earlier Cyrillic asset bytes.

`evidence/alphabet-feasibility-review-01/review.json` retains all four runs and
eight reviewed frames. Raw Vietnamese decomposed marks drift right in both dialogue fields.
With the same font bytes, NFC converts the diagnostic value to canonically
equivalent precomposed characters and the marks render attached. Greek and
Romanian sample pairs render in both header and body. This is limited role
acceptance for font 358 regular body and bold header; font 359 is not exercised
by this route. Continuation out of the sample, dense/narrow UI and full corpus
coverage remain pending. NFC is currently a probe option, not an implemented
production policy, and does not repair arbitrary shaping or bidi requirements.

Three focused tests cover default/explicit font ranges, rejection of an unrelated
script and preservation of controls and compatibility characters under NFC.
Keep logical and displayed values bound separately when adopting this mechanism;
never use NFKC, strip marks or change wording to conceal renderer failures.
Original game and restored preview hashes were verified after every run group.

## Regional CJK role probes

`tools/build_cjk_feasibility_probe.py --locale ja --output <new-directory>`
supports explicit `ja`, `zh`, `zh-TW` and `ko` probes with their respective
JP, SC, TC and KR Noto Sans CJK 2.004 faces. Local originals were verified against
the Sonic project's retained manifest before copying; their hashes, embedded
copyright/license metadata, source locations and OFL are retained under
`resources/fonts/vendor/noto-cjk`. No reference-project files were changed.

The extension helper requires explicit static-donor and CFF-conversion opt-in.
Only missing sample glyphs are converted to quadratic outlines and added; original
glyphs, advances and source vertical bounds remain preserved. Cu2Qu requests one
target font unit of approximation tolerance before integer glyf rounding; this
does not establish raster parity. Four focused tests pass, including rejection of
an unapproved static/CFF path and checking quadratic output. Default Cyrillic font
payloads remain byte-identical after this extension.

`evidence/cjk-feasibility-review-01/review.json` binds four runs and eight reviewed
frames. Each regional sample renders in header and body after the guarded original
English opening. Both fields use font 358, with different styles; these frames do
not verify added glyphs in font 359. The Japanese candidate also rebuilds byte-for-byte with the
regional recipe. This is bounded technical feasibility only: continuation from the
sample, dense line breaking, small UI, final corpus coverage and final serif/weight
matching are still pending. A Japanese pass is not substituted for Chinese or
Korean evidence. The original installation and restored preview remain unchanged.

## Guarded sample continuation

`--advance-reviewed-sample <locale>` binds a registered sample to its exact probe
pack, native font asset, installed text and reviewed header/body image regions
before sending one Return. Existing process, executable and foreground guards
still apply. Registry inclusion alone does not establish continuation acceptance.

`evidence/sample-continuation-01-ja/review.json` verifies the Japanese sample
transition to the original English menu, with NEW GAME selected. Both preview
payloads were restored and independently rehashed. Nine guard tests pass,
including wrong locale/font, changed installed text/font, erased header/body,
and rejection of the unchanged dialogue as a menu. Installed-payload unit fixtures
are synthetic; the separate run supplies actual Unity transition evidence.
`evidence/sample-continuation-batch-01/review.json` adds separate successful
continuation checks for Vietnamese NFC, Greek, Romanian, simplified/traditional
Chinese and Korean. All six final menu frames were visually reviewed. The batch
driver verifies the English menu labels and selected row before launching the
next locale, and stops on the first failure. Its positive/negative control uses
saved menu/dialogue images with a mocked child; actual Unity execution is recorded
separately. All ten guard/batch tests pass. Original and restored preview each
match 258 native files and 47 tables; all six task processes ended.

The earlier alphabet/CJK reports' pending continuation limitation is superseded
only for these exact seven samples. This does not establish production NFC,
full-corpus typography, dense wrapping, small UI or release acceptance.

## Complex-script production boundary

`python -m tools.audit_arabic_probe_numbers` reproduces a limitation of the
four-word Arabic diagnostic recipe using the original embedded Amiri font:
Arabic/Persian digit runs are guessed RTL and their glyph order is reversed.
Explicit LTR passes a pure-digit positive control, but is not a complete mixed
paragraph fix. The artifact-bound result is retained in
`evidence/arabic-number-boundary-01.json`; no font or game files are written.

`docs/COMPLEX_SCRIPT_RENDERING_PLAN.md` defines the proposed build-time compiler
and required runtime evidence. The owner approved that implementation boundary;
development is now in progress. The
existing failed Persian/Hebrew/Hindi baseline reviews are now linked directly
from the shared matrix; they were previously misleadingly labeled not-run.
The seven accepted sample continuation entries now also update their primary
progression and next-action fields. No failed mechanism is accepted by this
record reconciliation, and no target locale is removed.

`helltaker_localization/display_shaping.py` implements the initial directional
shaping component: ICU visual runs retain logical text and UTF-16 source ranges;
HarfBuzz receives the resolved run direction and explicit locale. Four tests
exercise Arabic/Persian numbers and Latin fragments, visible joining-form changes
with ZWNJ, supplementary-codepoint boundaries, and unsupported inputs. See
`evidence/display-shaping-foundation-01/report.json` for exact font, library and
code versions. This component has no native resource or runtime integration yet.
The C API boundary follows the [ICU bidi documentation](https://unicode-org.github.io/icu-docs/apidoc/released/icu4c/ubidi_8h.html).

`tools.build_latin_layout_probe` reuses the exact reviewed alphabet font bytes.
All 15 Latin matrix locale samples have cmap coverage in both roles. This is
static sample coverage, not full-corpus readability. Its Turkish short/dense pair
differs only at `local/m1.json:L0002`: the short case shows the unchanged trailing
`Helltaker — END`; the dense case wraps and hides that record. The paired native
captures and restored-installation hashes are bound in
`evidence/latin-layout-review-01/review.json`. Validate the assembled dialogue
block against both width and height before accepting production display output.

`helltaker_localization/display_layout.py` now provides the static Arabic/Persian
layout layer. ICU supplies legal breaks and paragraph-derived line runs;
HarfBuzz shapes each candidate line. The selected path minimizes line count over
those boundaries with explicit width and ink-height limits. Ordered records use
one total line-cell height budget, so a fitting first record cannot silently
hide the next one. Text, spaces and UTF-16 source ranges remain preserved;
unbreakable overflow is rejected.

Ten shaping/layout tests pass, including numeric order after wrapping, joining
controls, NBSP, composed-block overflow with a matching positive control, and a
nonmonotonic-width case that defeats greedy wrapping. Only the last case mocks
shaping/measurement; the other cases use actual ICU/HarfBuzz and the pinned Amiri
font. `evidence/display-layout-foundation-01/report.json` retains real Arabic and
Persian outputs and an accepted/rejected height pair. Native metric binding,
remaining scripts, font baking and renderer integration are still pending; the
earlier in-game Turkish truncation is not claimed fixed by these static tests.

`evidence/shaped-native-review-01/review.json` records a failed native integration:
complete shaped lines baked as single PUA glyphs fail Unity's dynamic font atlas
allocation (reported maximum 4096). The first line is absent while the original
English control prompt remains visible. This route is rejected; smaller positioned
clusters are the next concrete hypothesis. Original outlines/advances were preserved,
font-level bounds were corrected before the accepted build, and only native font
object 358 changed. No texture assets were modified. The untouched original and
restored preview each match 258 native files and 47 tables.

Five attempts are accounted for separately: missing report metadata stopped before
launch; a launcher action error stopped the next run; semantic reconciliation then
proved that AX error -25204 can still lead to the game window; changed native title
bar geometry stopped the opening guard; the corrected geometry passed before a
foreground guard stopped Return; finally a capture-only opening route exposed the
font-atlas failure. No failed attempt is treated as rendering or progression success.
The launcher now checks the resulting game window after one Play action without
repeating input. Opening/sample/menu guards handle the two observed native title
bar heights without rescaling content. Twelve guard tests pass. Chapter/phase
guards retain their earlier size restrictions; foreground checks remain mandatory.

The subsequent cluster prototype is recorded in
`evidence/shaped-clusters-review-01/review.json`: five actual opening captures
exercise Arabic mixed digits/Latin, Arabic marks and Persian ZWNJ. Smaller
positioned clusters remove the observed atlas failure. A paired Arabic mark run
also fixes crowding by synchronizing the serialized Unity font ascent, descent and
line spacing with the embedded font; font bytes and text are identical in that
pair. Twelve shaping/layout/baking tests pass, including serialized cluster geometry
and PUA-collision checks. The current Arabic recipe reproduces the tested native
asset. Only font object 358 changes; textures and engine remain untouched.

This is a bounded prototype, not a completed localization compiler. Combined
shaped dialogue, continuation, header/small UI, final corpus and Hebrew/Hindi/Thai
remain unverified. The original and restored preview each match 258 native files
and 47 tables; all five probe processes are absent. New translation remains on hold.

`evidence/complex-itemization-01/review.json` extends static shaping/layout/baking
to Hebrew, Hindi and Thai using pinned OFL donors and explicit script runs.
Twenty-one focused tests pass. Arabic/Persian assets reproduce the previously
reviewed native bytes; the three new scripts have unlaunched diagnostic builds.
A font/pack-bound opening guard passed, but the foreground safety check rejected
Return while another application was active. No key was sent; original and preview
files remain verified. Combined dialogue and continuation are still pending.

`evidence/cluster-pool-01/review.json` records optional reuse of identical shaped
clusters across occurrences. All five sample outputs preserve exact serialized
geometry and metrics; repeated lines no longer allocate fresh PUA codes. Nineteen
focused shaping/layout/baking tests pass, including exhausted-capacity rejection
and preservation of secondary Unicode cmap reservations. Final Arabic builds are
byte-identical. Pooled native rendering and full-corpus capacity remain unverified;
the previously reviewed unpooled candidates are unchanged. No game was launched
while the read-only foreground check still identified the owner's other game.

`evidence/native-layout-inventory-01.json` binds all 735 text renderers to original
scene bytes: 728 UI.Text fields and seven numeric TextMesh fields. The UI fields
form 15 static font/style/size/rectangle/overflow profiles. All have fixed anchors,
rich text enabled and best fit disabled; 535 allow overflow, so their serialized
rectangle must not be treated as a clipping limit. Canvas and runtime layout remain
separate checks.

`evidence/native-layout-review-01.json` corrects earlier font-role coverage claims:
all 60 GoalSprite components reference font 358 for both nameText and dialogueText.
Header/body readability and sample continuation remain valid bounded evidence;
native added-glyph coverage of font 359 remains unverified. The current matrix and
probe recipe descriptions reflect this correction; historical receipts are retained.

`evidence/display-consumer-bindings-05.json` joins 562 of 565 external visible
records to concrete renderer dispatch, alongside all 404 initial display fields,
331 protected initial fields and 439 dialogue nodes. Source text, native pointers
and upstream evidence hashes are checked. Credits dispatch is bound to the reviewed
method bytes. Three external records retain explicit unresolved renderer mappings;
they are not removed from translation scope. Protected URLs/blank rows can have
display consumers without becoming translation units.

The four volume labels bind to 60 font-359 fields at size 30; the 90 other initial
High occurrences retain terminology-only references and separate initial mappings.
`evidence/display-consumer-review-02.json` records eight passing tests and corrects
the earlier unconditional style description. Speaker control 666 writes bold only
inside the runtime `newChara != null` branch. Nine serialized nodes have a nonzero
pointer, but this alone does not prove the object's runtime lifetime. Each block
retains an unresolved effective style: prior state and rich text still matter.
The exact reviewed coroutine bytes are pinned before reusing this rule. The older
report remains historical evidence; its unconditional `bodyStyleOverride` must not
be used as compiler input.

`evidence/shaped-clusters-review-02/review.json` records the native separator pair
and Arabic combined-dialogue continuation. U+2028 survives the table reader but
renders as no visible separator in the tested original font-358 field: `UPPER`
and `LOWER` remain on one baseline. It is rejected as a production line-break
mechanism; a serializer roundtrip alone must never certify wrapping.

The two-line shaped Arabic sample displays both records, Arabic digits, Latin
fragments and marks; an exact font/pack/image-bound Return reaches the English
main menu. This is bounded regular-body display and continuation evidence, not
full-corpus, font-359, wrapping or other-script acceptance. One earlier attempt
rejected input after losing focus. All five recorded task processes ended, and
the preview's 258 native files and 47 tables were verified restored. The original
installation was independently verified unchanged.

`evidence/itemized-runtime-review-01/review.json` extends bounded native display
and menu-continuation evidence to Persian and Hebrew. The reviewed two-line
samples retain ZWNJ/niqqud, digits and Latin run order without visible clipping.
The Hebrew sans donor remains diagnostic, not final style approval. Exact
font/pack/frame bindings now guard both openings and sample continuations.
Five completed runs restored the preview; original and preview hashes match
their respective 258-native-file and 47-table baselines. Hindi/Thai native QA,
font-359 small UI, wrapping and full-corpus acceptance remain open.

`evidence/itemized-runtime-review-02/review.json` adds Hindi and Thai two-line
native display and menu-continuation checks. Hindi conjuncts/pre-base vowels and
Thai stacked marks/SARA AM remain visible alongside native digits and Latin
fragments. Six completed runs restored the preview, with original and preview
baselines independently verified. All five complex scripts now have bounded
regular-body sample continuation evidence. This does not close the shared gate:
native wrapping, font-359 small UI, final styling and full-corpus validation remain
unverified. Diagnostic sans donors are not final artistic approval.

`helltaker_localization/dialogue_rows.py` plans a separate compiled table carrier
for the existing GoalSprite two-slot assembly. It appends complete display lines,
retains all original bytes/values/indices, and records the required node remap.
For an unterminated final source row, it explicitly adds a boundary before the
new rows. More than two lines, missing logical suffixes, changed source values,
choice sentinels and embedded separators are rejected. Five focused tests and
an original-English table example are recorded in `evidence/dialogue-row-plan-01`.
This is not a translation pack: scene remapping, PUA encoding, measured layout,
transactional installation and native runtime verification remain to implement.

`tools/build_dialogue_scene_plan.py` now builds the diagnostic carrier together
with its native scene remap. `helltaker_localization/dialogue_scene.py` locates
speech-array spans through managed metadata, verifies original values, patches
only those spans and decodes every field again. The real level1 example changes
only object 684 among 723 objects, mapping node 3 from `[6]` to `[9,10]`.
`evidence/dialogue-scene-plan-01` records nine passing tests and exact native
container read-back. This supersedes the scene-remapping implementation gap above;
measured layout, shaped encoding, joint runtime rollback and in-game verification
remain pending. These diagnostic carriers are separate from validated translation
packs and must not be installed through the ordinary fixed-row pack path.

`tools/dialogue_scene_runtime.py` verifies a diagnostic pair by rebuilding it from
the bound plan and original assets, then reuses `PreparedSwap` for preview-only
application. Its context manager restores both files when either application or
the launch body raises. `evidence/dialogue-pair-rollback-01/review.json` records
an actual preview failure between writes and a complete-pair positive control;
both restore every baseline hash. Twelve tests include external-change preservation.
This closes the handled-exception rollback gap, not native rendering. Independent
atomic replacements are not a multi-file transaction; a killed process or power
loss still requires recovery from retained backups. No game was launched in these
two application tests.

`tools/build_dialogue_opening_probe.py` produces a recognizable appended-row
opening pair. The guarded runner's `--dialogue-pair` path accepts only the opening
scene/table, rejects other layers, and restores both resources. One Return is
allowed only with a reviewed `--dialogue-pair-guard` bound to the exact scene,
table, font asset and screenshot pixels.
`evidence/dialogue-opening-review-01` records a real capture: appended rows 23/24
display `COMPILED FIRST LINE` above the intact ENTER/A prompt. The runner's own
between-write failure injection launches no game and restores both files; all
12 focused tests pass. Original and preview baselines were verified afterward.
`evidence/dialogue-opening-continuation-01` additionally verifies that one guarded
Return reaches the original Beelzebub introduction. This proves native appended-row
dispatch and continuation, not measured long-line wrapping or shaped encoding.

`tools/build_dialogue_long_probe.py` compares the complete original 114-character
sentence `local/11_1.json:L0026` plus the original ENTER/A prompt in the opening
route. At the original size 36, the sentence wraps and the prompt disappears.
At size 30, generated `<size=30>` wrappers let native automatic wrapping display
the entire sentence and prompt on three visible lines. Logical text and original
table rows remain unchanged. `evidence/dialogue-long-review-01/review.json` records
the controlled comparison and guarded continuation; the following introduction's
text pixels exactly match the original-size introduction. All 14 focused tests
pass and all original/preview native and table hashes match their baselines.
Size markup is confined to diagnostic compiled rows;
authored-translation validation still rejects unreviewed markup changes. The helper
rejects noninteger/out-of-range sizes and nested markup. This controlled result is
not an automatic fitting policy, final readability approval, or proof of complex-script
line reordering. Those remain required before the shared renderer gate can pass.

`display_layout.fit_block` now checks explicitly supplied sizes from largest to
smallest against the complete ordered records, rectangle, line height and native
explicit-line count. It retries only typed geometric overflow; invalid text,
unsupported scripts and font failures propagate. The caller must supply consumer-bound
metrics and permitted sizes; there is no implicit minimum-size or readability policy.
Twelve layout/shaping tests include a real Arabic two-record case where size 36
exceeds the native slot count and size 30 preserves both full records, plus rejection
of a too-large-only candidate list. `evidence/shaped-fitting-plan-01` applies the same
planner to three repetitions of each existing mixed-script sample plus its tail.
Arabic/Persian/Hebrew/Hindi have static two-line plans at 33/34/31/29 respectively;
Thai has no permitted fit at 36 through 28 and is rejected without lost text.
These use provisional donor line metrics, not rebuilt native fonts: baking,
resource integration and actual long complex-script rendering remain pending.

The builder's `--clusters --reuse-clusters --fit-long` path now connects fitting
to prepared glyphs. It scales positioned outlines and advances together while
retaining original glyphs, and checks rounded ink/advances against the native
rectangle. Outward rounding of unrounded ink bounds prevents a fractional-unit
cell underestimate after scaling. This path changes only prepared glyphs; the
native UI font size stays 36. It does not insert size tags into authored text.
`evidence/fitted-long-ar-review-01` records the Arabic three-group sample plus
its complete marked tail at effective size 33: both native lines are visible,
Latin/digit runs keep their order, and guarded continuation reaches the menu.
The final rebuild is byte-identical to the runtime-tested font and pack. Original
and preview baseline hashes match. Twenty-five focused tests pass; static font
fixtures now read the hash-verified original instead of racing temporary preview
swaps. Named guard variants retain their canonical locale and exact payload binding.
The menu has full-frame visual acceptance; an older cross-font pixel template
was rejected and is not credited as automated acceptance. Other long complex-script
samples, split-record reassembly and final readability/corpus checks remain pending.

`evidence/fitted-raster-review-01` records an important counterexample: Hebrew at
effective size 31 had measured width 959.853 in a 960-unit field, yet the native
renderer wrapped the final letter and clipped the trailing record. The fitter now
checks an outward-rounded per-cluster raster advance/ink bound before accepting a
size. This bounds floor/nearest/ceil pixel rounding rather than asserting Unity's
exact rounding rule. Size 31 has bound 990 and is rejected; size 30 displays the
complete block and advances to the menu. The height estimate now uses requested
ink plus original target metrics, with final baked geometry checked again.
Twenty-nine focused tests include mixed-rounding bounds, the real Hebrew regression and explicit Thai
floor rejection. `--minimum-size` permits a declared diagnostic floor (24–36),
not a universal readability policy. Hindi29 and Thai25 captures from before the
raster-bound change show complete blocks but no continuation; Persian34 has only
an opening capture. They are not acceptance of the latest recipe. Remaining
long-script candidates must be rebuilt and checked against the new bound.

The final raster-bound recipe now reproduces all five dense-dialogue candidates
byte-for-byte. `evidence/fitted-five-script-review-01.json` records native complete
blocks and guarded continuation to the menu for Arabic32, Persian33, Hebrew30,
Hindi28 and Thai24 (effective sizes; native UI size remains 36). All mixed Latin
and digit runs retain their order; the second records remain visible. Thai24 is a
bounded diagnostic, not an approved production size floor. The four new Arabic/
Persian runs and retained Hindi/Thai/Hebrew runs restore their temporary payloads;
258 native files and 47 tables match both original and preview baselines.
The configuration helper reconciles a unique task-owned CoreGraphics configuration
window with its AX title and observes its unique Play! button. AXPress can time out
while the launcher remains open, so the helper now requires exact executable and
foreground PID identity plus an AX hit-test at that button before one native mouse
click. It still requires the actual game window and absence of the configuration
window afterward; it never repeats an ambiguous action in the same launch.
Regression: a wrong foreground app, wrong hit-test PID/title, missing button or
unknown window state must reject before either mouse event. Native capture has a
bounded 30-second timeout: a partially written image is not command completion or
visual acceptance, and a timeout still stops inputs and restores the preview.
Thirty-four focused display, fitting and guard tests pass. Font 359/settings UI,
shaped split-record integration and full-corpus acceptance remain open; this
milestone closes the five dense-body samples only.
