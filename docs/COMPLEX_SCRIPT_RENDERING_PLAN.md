# Complex-script rendering decision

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

This is a substantial extension beyond the current four-word diagnostic recipe.
Owner decision is required before implementing it under the font workflow's
early-feasibility stop rule. It does not authorize engine replacement, texture
changes, publication, deployment or exclusion of any target language. While that
decision is pending, independent Latin/Cyrillic coverage/layout checks remain
possible; they cannot accept the failed complex-script paths.

## Evidence and completion conditions

- Existing baselines: `evidence/script-family-review-01.json`, per-locale reviews,
  and Arabic `evidence/renderer-probe-10/review.json`.
- Numeric boundary: reproducible module `tools.audit_arabic_probe_numbers`, with
  actual original Amiri donor bytes and positive LTR control.
- Completion requires artifact-bound actual-renderer evidence for each required
  mechanism, both font roles, applicable native widths and dialogue continuation.
- Production integration and final-corpus coverage remain distinct from early
  synthetic feasibility. No full locale or release acceptance is granted here.
