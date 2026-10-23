# Complex-script rendering decision

## Current scope: dialogue only (October 23, 2026)

The owner excludes menus and settings from this task. Font 359/settings acceptance
is no longer a completion condition. Preserve previous evidence as history; do not
resume menu probes or search for more font candidates. Dialogue body, speaker text
and dialogue choices remain relevant. Original textures remain unchanged.

Finish the existing static compiler and candidate validation in the background.
Do not launch Unity or send native input without renewed explicit authorization.
The current closeout and finite live-check plan are in CHECKPOINT.json under
`dialogueOnlyCloseout`; historical remaining-work lists below are superseded where
they require menus/settings. Synthetic feasibility is separate from final translated
corpus coverage and packaged-game acceptance.

The final-pass direct-entry regression exposed a wrong scene target: chapter `x`
enters `GoalSprite.Dialogue(8)` in `OnTriggerEnter2D`; node 0 is the subsequent
Beelzebub introduction. The old alias patched node 0 and therefore left the
English opening visible. The builder now derives its entry from the shared
`trigger_entries` rule and the scene's chapter field. Native rebuilding rejects
an alias to another node, even when that node's source indices are valid.
Regression: decoded output must replace node 8's `[19,20]`, retain its outcome
`[0]`, and preserve node 0's `[1,2]`.

The corrected combined candidates now pass native rendering and continuation for
Arabic, Persian, Hebrew, Hindi and Thai. See
`evidence/dialogue-composition-acceptance-01/report.json`: ten inspected frames,
both prepared rows visible in each script, one guarded Return per locale reaching
the original Beelzebub introduction, exact payload binding and complete restoration.
The owner authorized focus as needed to complete these checks, superseding the
earlier single-session limit for this task. No new fonts or menu experiments were
needed. This closes the prepared dialogue-rendering milestone; final translated
corpus, localized speaker/choice content, installation and release remain separate.

The current native Unity UI.Text path has recorded shaping/direction failures for
Arabic, Persian, Hebrew and Hindi. Thai has a readable short baseline but no
accepted mark-placement/line-breaking mechanism. None is excluded from the target
set. Existing text and glossary work remains preserved, and new translation is
still on hold.

The four-word Arabic prototype is useful bounded evidence, not a production
compiler. Its Arabic-range word detection includes digits, then guesses RTL for
each span. `evidence/arabic-number-boundary-01.json` reproduces reversed Arabic
and Persian digit glyph order. Setting LTR for pure digits passes the matching
static control, but does not solve mixed paragraphs. The original sample never
contained these digits, so its recorded acceptance remains valid.

## Proposed implementation boundary

Develop a build-time display compiler within this project, reusing the existing
adapter and proven outline-baking path. Keep authored logical Unicode unchanged;
bind every derived display string to its source ID, text version, font role and
layout constraints. First prove Arabic/Persian mixed text, numbers, punctuation
and joining controls; then validate Hebrew, Devanagari and Thai separately with
appropriately licensed, pinned fonts. A pass for one script cannot accept another.

The compiler must resolve bidi runs before shaping, preserve numeric and Latin
order, choose valid break opportunities, and produce lines for the actual native
widths. Shaped clusters/PUA mappings need collision and capacity checks, stable
rebuilds, exact native read-back, and explicit rejection of unsupported dynamic
values or markup. Both font roles and actual text consumers need verification.
No silent fallback to unshaped text is allowed. Word-level glyph baking by itself
does not establish these properties.

Use synthetic samples until renderer feasibility passes. Validate narrow UI,
dense multiline dialogue, mixed Latin/RTL/digits, marks and joining controls,
spaces, punctuation, and transition to the next semantic state in the isolated
preview. Verify unchanged original assets and restoration after each run. If the
build-time path cannot represent an actual dynamic consumer safely, document the
exact boundary before proposing any executable/engine change.

The owner approved this implementation boundary in the current chat: “Да,
разработать обработчик по плану”. The earlier approval prerequisite is satisfied.
It does not authorize engine replacement, texture
changes, publication, deployment or exclusion of any target language. Independent
Latin/Cyrillic checks do not accept the failed complex-script paths.

The first component is `helltaker_localization/display_shaping.py`. It resolves
visual runs through macOS ICU and shapes each logical run with its resolved
direction. Arabic/Persian digit order, retained Latin text, ZWNJ joining effects,
UTF-16 index boundaries and explicit rejection paths have static tests. The
artifact-bound report is `evidence/display-shaping-foundation-01/report.json`.
It is not yet connected to font baking or native resources. Script itemization
and the remaining scripts are still implementation work.

`helltaker_localization/display_layout.py` adds ICU legal line boundaries and
paragraph-derived line runs, followed by line-specific shaping and measurement.
It selects a minimum-line path through the legal boundaries instead of assuming
widths are monotonic. Ordered source records share one height budget; empty lines
consume a cell, and overflow rejects the whole result rather than dropping text.
`evidence/display-layout-foundation-01/report.json` binds the implementation,
font and static positive/negative cases. Its explicit numeric line-cell budgets
are not yet verified against native Unity baseline and line metrics. That binding
and actual packaged rendering remain required before treating truncation as fixed.

The first native integration is rejected: `tools/build_shaped_dialogue_probe.py`
bakes complete lines into PUA glyphs, preserves original glyphs/advances and changes
only font object 358. It binds the actual 960x120 body rectangle, size 36 and line
spacing 1. A capture-only opening route exercised the first baked line on that
same text component. The line was absent, with an explicit Unity dynamic-font
atlas allocation error at its 4096 limit. See
`evidence/shaped-native-review-01/review.json` for all five attempts, static repairs,
exact artifacts and restoration. The line-glyph path is not a usable compiler.

The smaller-cluster follow-up now passes bounded native samples; see
`evidence/shaped-clusters-review-01/review.json`. `display_baking.py` preserves
HarfBuzz cluster outlines, offsets and cumulative advances in visual order.
Arabic mixed digits/Latin, Arabic marks and a Persian ZWNJ sample are visible
without the atlas failure. The first mark sample exposed stale serialized font
metrics: updating embedded hhea alone left Unity's `m_Ascent`, `m_Descent` and
`m_LineSpacing` unchanged. A paired run changes only those three fields and
separates the marked line from the unchanged English prompt. Rebuilds now synchronize
these font fields with the embedded font at its stored native font size.

Regression: retain identical font bytes and table text when comparing the stale
and synchronized metrics. Cluster outline reconstruction must match the earlier
whole-line geometry within one font unit without adding padding between joined
letters. Never increase atlas limits or change texture/engine assets.

Next verify the combined dialogue block and continuation, including guards bound
to the changed line metrics, then complete the remaining scripts. Attempting to
replace the protected opening control prompt with a second sample was rejected
by pack validation before launch; that optional route was removed. The existing
control protection remains in force. New translation remains on hold.

The five-script static foundation is recorded in
`evidence/complex-itemization-01/review.json`. Bidi runs are subdivided into the
locale script and Latin, with explicit HarfBuzz script tags. Common/inherited
characters retain contextual script assignment; other scripts reject explicitly.
Pinned OFL Noto Sans merged donors supply Hebrew, Devanagari and Thai diagnostic
glyphs. Tests cover Hebrew marks/numbers, Hindi prebase vowels/conjuncts and Thai
mark positioning/dictionary breaks. All five synthetic resource builds pass
serialization checks; Arabic and Persian assets remain byte-identical to the
previous native candidates. The three new scripts have no native acceptance yet.

The exact font/pack-bound opening guard passed in
`evidence/shaped-clusters-dialogue-01-ar`, but the foreground guard stopped Return:
the observed active PID belonged to StarCraft II. No input or repeat activation
attempt followed; restoration passed. This is a current runtime-input constraint,
not a renderer defect or a reason to bypass focus protection. Resume the preserved
candidate only when task-owned foreground can be verified. Before additional runs,
reconcile any live task process; do not treat a recorded receipt as proof of one.

`evidence/cluster-pool-01/review.json` adds optional per-font cluster reuse. Identity
includes the serialized outline, advance and bearing, so identical source letters
with different shaped positions are not conflated. Allocation reserves all Unicode
cmap subtables, keeps per-occurrence source mappings and rejects capacity exhaustion
for unseen shapes. Existing shapes remain reusable after the pool fills. Deterministic
caller record/line order determines new codepoint allocation. A failed in-memory
compilation must be discarded; pool mutation is not transactional.

Regression: 101 repeated Arabic lines consume the same slots as the first line;
an unseen advance at full capacity rejects. A code reserved only in a secondary
Unicode cmap must survive. Pooled read-back must preserve points, contour endpoints,
flags and advances across all five script samples. These checks pass, and two final
Arabic builds are byte-identical. This does not establish full-corpus or runtime
atlas capacity. `--reuse-clusters` remains opt-in until actual native QA; existing
reviewed unpooled candidates are preserved.

The native layout inventory now covers all 735 text renderers; see
`evidence/native-layout-review-01.json`. It identifies 15 static UI profiles and
corrects the earlier assumption that the dialogue header uses font 359. In all
60 GoalSprite components, the header uses font 358 bold at size 40 and body uses
font 358 regular at size 36. Verify font identity from scene pointers and actual
consumer fields, never from a visual role or a builder's family label. Regression:
header/body screenshots cannot satisfy acceptance for a second font asset when
both fields point to the same asset. Existing seven-locale dialogue evidence does
not accept added glyphs in font 359.

External tables are loaded as line records. The current adapter correctly rejects
newlines that would shift runtime row indices. A wrapped static layout therefore
needs a verified native serialization mechanism before production integration;
do not insert newlines or disable protected-value validation to make it fit.
All UI fields enable rich text, which the plain synthetic compiler has not yet
handled generally. For 535 overflow-enabled fields, local rectangle dimensions
also do not establish visible safe bounds. Preserve these distinctions when
joining source records to native budgets.

The initial join is now `evidence/display-consumer-bindings-04.json`: 562/565
external visible records have concrete field mappings, all 404 initial display
fields retain their own identities, and all 439 dialogue nodes retain ordered body
records and engine composition. Conditional pause labels preserve their dispatch
priority. Credits bind their serialized index/table selector to the exact reviewed
method. Known missing original references remain explicit; no words are invented.

Font 359 QA should use the actual pause-menu volume fields (for example level0:481
and level0:482) and local/m.json rows 15–18, not the dialogue header. Regression:
an unbound initial High field with a terminology reference must not be promoted
to a proven runtime overwrite. Protected displayed URLs and empty rows remain
protected. Speaker control 666 makes effective body style state-dependent; do not
use the serialized regular style as unconditional runtime truth. Three external
records still lack a confirmed display route in the joined evidence.

`evidence/latin-layout-review-01/review.json` establishes a layout regression:
extending the first body record to wrap onto two lines hides the unchanged next
record. The compiler must validate assembled native dialogue blocks against both
width and height; coverage of individual strings is insufficient. Retain this
paired short/dense case when implementing that check.

## Evidence and completion conditions

- Existing baselines: `evidence/script-family-review-01.json`, per-locale reviews,
  and Arabic `evidence/renderer-probe-10/review.json`.
- Numeric boundary: reproducible module `tools.audit_arabic_probe_numbers`, with
  actual original Amiri donor bytes and positive LTR control.
- Completion requires artifact-bound actual-renderer evidence for each required
  mechanism, both font roles, applicable native widths and dialogue continuation.
- Production integration and final-corpus coverage remain distinct from early
  synthetic feasibility. No full locale or release acceptance is granted here.
