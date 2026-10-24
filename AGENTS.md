# Helltaker runtime ownership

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

When rebuilding plain dialogue carriers, bind the CanvasScaler and raster scale
as well as local rectangle size. `tools.plan_native_body_fit` handles normal
legacy UI.Text without changing authored wording or font bytes. Regression: the
Japanese Justice question fits the 960-unit outline model, but its integer glyph
advances occupy 646 pixels in a 640-pixel native box at scale 2/3. Reflow the
complete logical text; keep closing punctuation attached and verify native output.
