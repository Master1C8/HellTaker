# Source-only archival

Owner requested source-only archival of the current project on2026-11-03.
Read ARCHIVAL.md and the canonical workstation protocol at
/Users/antonkrutov/Desktop/ProjectStorageAudit/policies/SOURCE_ONLY_ARCHIVAL.md.
Preserve authored text/glossaries, font sources/licenses, source contracts and
current evidence. No game launch, new review/model request or publication is
part of archival. Retain actual historical acceptance boundaries below.

# Helltaker runtime ownership

Owner correction, October 25, 2026: do not add internal editorial or validation
status such as "Draft translations" or "Final in-game validation pending" to
installer windows or bundled player guides unless explicitly requested. Keep
actual acceptance status in technical verification records. Regression: both
macOS and Windows builds and their player guides omit the rejected footer.

Owner instruction, October 23, 2026: do not repeatedly take desktop focus.
Continue development, builds, static validation and saved-frame review in the
background. Do not launch or activate the native preview, press its configuration
button, or run foreground input automation without renewed explicit owner
authorization. A request to continue work does not waive this preference.

The current native capture runner requires `--allow-foreground` before any live
launch because Unity startup itself may activate a window. Supply that flag only
under the explicit authorization above. Failure-injection paths that stop before
launch remain usable for background rollback validation. Do not bypass focus
checks or claim that process-targeted key events prove background compatibility.

Regression: while the owner works in another application, an ordinary renderer
probe command must reject before creating its output directory, modifying preview
files, launching Unity, or activating any window. Static builds and tests continue.
No background native-input path is currently verified.

Before any authorized native capture changes preview files or launches Unity,
check the active macOS console with `tools.native_capture_preflight`. A locked
or unknown console must reject before mutation; do not retry activation while
the screen remains locked. Resume only after the console is unlocked.

Regression: with valid foreground authorization and an otherwise valid locale
archive, a locked console rejects for that reason, creates no capture directory,
does not launch Unity, and leaves all 79 preview files unchanged. An unlocked
fixture tests the guard's positive path, not actual native runtime acceptance.

For ordinary dialogue states, matching background artwork alone does not allow
input. Require fresh visible body text and the native continuation prompt through
`tools.screenshot_dialogue_readiness`, alongside the existing PID/window and
scene guards. Keep menu/choice/puzzle checks separate. Regression: the saved
German opening with artwork but no text rejects; its later complete opening
passes. This saved-frame check does not establish a successful live transition.
Measure the continuous-ready interval against stable scene art and cue presence;
the cue's animated template phase is matched on the fresh action frame. A blinking
cue must not continuously reset readiness while its scene and text remain ready.

When rebuilding plain dialogue carriers, bind the CanvasScaler and raster scale
as well as local rectangle size. `tools.plan_native_body_fit` handles normal
legacy UI.Text without changing authored wording or font bytes. Regression: the
Japanese Justice question fits the 960-unit outline model, but its integer glyph
advances occupy 646 pixels in a 640-pixel native box at scale 2/3. Reflow the
complete logical text; keep closing punctuation attached and verify native output.
Also reflow a lone, very narrow trailing whitespace unit within a sentence, while
preserving intentional complete short sentences. Regression: the Vietnamese
Loremaster line must not leave “nữa.” alone; the accepted Japanese “どうして？”
sentence stays separate. Preserve every authored word and all font bytes.

A live Unity PID can precede registration of its native window. An empty initial
inventory must still enter the existing registered-app launcher guard: it activates
only the verified PID and requires an observed Play control before clicking.
Use `tools.screenshot_startup` for bounded native-window observations before
capture. Regression: empty inventories followed by the owned window become
actionable; an identical title from another PID and an ambiguous configuration/game
pair never permit input. Before a screenshot-route key, use the bounded exact-PID
window wait in `tools/screenshot_guarded_key_window_wait.swift`; a transient empty
window-server list must not become immediate input or an unguarded retry. Reject
ambiguous windows and retain the final foreground check before event creation.

For standard chapter-selection states, require the complete strip and expected
active index with `tools.screenshot_chapter_readiness`; small corner crops alone
are insufficient. Keep the pre-settle and final native frames plus probe metrics.
Regression: the Italian step-4 replay dialogue rejects for a missing chapter strip;
the complete chapter-I strip passes and a complete chapter-II strip rejects for
its wrong selection. A saved-frame regression does not establish the cause of an
extra live transition or prove its repair.

Use `tools.prepare_screenshot_continuation` for a new capture/review run. Bind every
review prompt's final PNG directory to the new manifest, including references to
older ancestor runs. Regression: an Italian review must inspect the current12
hash-matched PNGs, not two partial files in an earlier output directory. Reuse a
complete restored capture for a corrected review; retain the prior failed report.

Screenshot-route key pairs use `tools/screenshot_guarded_key.swift`: private event
state, zero modifier/autorepeat fields, physical-held-key rejection, and release
before the post-input foreground/state check. Preserve exact PID/window guards
and per-state captures. Regression: one Return at the short Justice/Helltaker
boundary must reach the expected next speaker, without skipping to Justice's
question. A successful retry or a private event source alone does not establish
the cause of an earlier extra transition or background-input compatibility.

Authorized native capture may proceed while reviewed language CLIs finalize.
Keep one native owner and at most three live review CLIs. Native-prefetched sets
remain unaccepted until every PNG is visually reviewed; start their review only
after the capture owner stops and restores. Preserve separate native/model job
identities and never duplicate a live request. A completed visual/technical pilot
receipt can qualify capture progression while CLI finalization and incomplete
usage stay explicitly tracked. Regression: three reviewing/finalizing CLIs do
not prevent a fourth language's native-only capture, and that capture starts no
fourth model request. Coordinator replacement must verify the old exact PID's
exit and adopt surviving workers before new dispatch.

The Examtaker phase-I puzzle guard compares the unchanged21 counter and the
player's grid cell via `tools.screenshot_examtaker_readiness`, not an exact idle
sprite pose. Regression: the saved Swahili step23 and reference have the same
counter/player cell but a 6.5px head/pivot shift; both pass. An adjacent66.7px
cell, missing marker or changed counter rejects. Saved-frame fixtures establish
recognition only; verify the next native transition separately.

Cold Windows rebuild regression: create the task-owned .build-app parent before
mktemp even when no Mac build has run. Both normal builders restore/verify their
own pinned pack set; an edited existing pack is preserved and rejected. Mac
verification can use a fresh explicit HELLTAKER_SWIFT_SCRATCH_PATH.
