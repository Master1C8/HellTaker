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
