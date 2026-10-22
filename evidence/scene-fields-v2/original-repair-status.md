# Original-game repair checkpoint

Owner decision: investigate and fix original defects before continuing translation. All textures remain excluded from changes.

The phase-one hint remains unresolved. The conservative geometry model escapes its analysis bounds and proves neither reachability nor unreachability. Comparison of pauseMenu.hint across level21–27 found DLC=true in all seven scenes; hints in level21–26 are active and level27 is inactive. Activity alone therefore does not justify disabling phase one's hint.

A separate candidate assembly patch normalizes the shared secret-scene table path from Windows separators to forward slashes. Exactly two bytes change, and reopening all 439 method bodies confirms only the two expected string operands differ, in secret_V.Start and secret_VI.Start. The original and installed game remain unchanged. Positive source and altered-source/already-patched rejection checks pass. This is not runtime acceptance: the shipped Mono path behavior and the actual secret scene still need verification.

No missing English dialogue was invented. Phase-six out-of-range dialogue entries and inactive original leftovers retain their earlier evidence and unresolved/full-acceptance limits. New translation remains on hold.

The previous native QA attempts stopped safely on foreground focus loss. Do not repeat the same focus-sensitive launch without a materially changed condition or remove its safety guard merely to continue.
