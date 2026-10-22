# Original-game repair checkpoint

Owner decision: investigate and fix original defects before continuing translation. All textures remain excluded from changes.

The geometry-only phase-one model remains inconclusive: it escapes its bounds. A separate ordinary-movement bound now establishes that the player cannot reach the off-board hint with the serialized 21 moves: horizontal trigger contact requires more than 24.3 units of travel. This bound ignores all obstacles, so extra barriers cannot invalidate it. It assumes normal game execution, not external modification or engine/coroutine bugs. The candidate `build/phase1-hint-repair-02/level21` disables only GameObject 62. Reopening all 958 scene objects verifies one 1-to-0 byte change in that object and byte-exact preservation of every other object. No source text or texture changes. Runtime acceptance remains pending, including the effect of skipping this object's Start.

Comparison of pauseMenu.hint across level21–27 found DLC=true in all seven scenes; hints in level21–26 are active and level27 is inactive. Activity alone does not establish reachability. The phase-one decision additionally uses the movement bound and missing table indices, not this comparison alone.

A separate candidate assembly patch normalizes the shared secret-scene table path from Windows separators to forward slashes. Exactly two bytes change, and reopening all 439 method bodies confirms only the two expected string operands differ, in secret_V.Start and secret_VI.Start. The original and installed game remain unchanged. Positive source and altered-source/already-patched rejection checks pass. This is not runtime acceptance: the shipped Mono path behavior and the actual secret scene still need verification.

No missing English dialogue was invented. Phase-six out-of-range dialogue entries and inactive original leftovers retain their earlier evidence and unresolved/full-acceptance limits. New translation remains on hold.

The previous native QA attempts stopped safely on foreground focus loss. Do not repeat the same focus-sensitive launch without a materially changed condition or remove its safety guard merely to continue.

## Phase-one movement review

Bound inputs and all five effective player clips are bound by SHA-256 in `phase1-hint-repair-02.json`; the builder verifies original native files, decoded component bytes and the reviewed game assembly before writing a new candidate output.

- `Player.Update` reads cardinal raw axes, suppresses vertical input when horizontal is nonzero, checks `inMovement`, clears `playerTurn`, and refuses a new move when `will == 0` (IL 00da–012b). `Moving.Move` adds that unit displacement to the current position; `SmoothMovement` interpolates to that endpoint without overshoot.
- `Player.AttemptMove` starts `Waiter` after a successful move. `Waiter.MoveNext` calls `MinusWill` before restoring `playerTurn`; `MinusWill` subtracts one for the initial 21 (<50) value. A blocked void-wall attempt restores the turn without movement; other blocked attempts spend a turn. Neither increases available travel.
- All four `stfld will` sites in the reviewed assembly are the decrement plus secret_V.Update, secret_V.OnTriggerEnter2D and secret_VI.OnTriggerEnter2D. No secret_* component exists in level21. The remaining address reads of will feed Int32.ToString. No replenishment route was found for this scene.
- The player controller and override resolve to five sprite-only clips, without events or transform bindings, and root motion is disabled. The player Rigidbody2D is kinematic. The inspected position assignments include movement, unrelated object animation, and Player.EndingCancel (vertical +1 only). None supplies the missing horizontal travel in ordinary phase-one play.
- The only hint field read is pauseMenu.Update; DLC=true bypasses its reposition-to-player branch. No other incoming custom reference targets the hint. Its initial hierarchy has no Animator. The hint's own OpenMask only moves it after dialogue; it does not provide an initial trigger route.
- InputManager contains six Horizontal/Vertical entries, all keyboard/button or joystick axes. No mouse-delta axis is used for player movement. The bound assumes the normal raw-axis range [-1, 1].

Validation: two focused tests passed. The real source builds successfully; supplying the already repaired scene while keeping earlier assembly/input guards satisfied rejects at the scene fingerprint and creates no output. Existing, out-of-build and input-descendant output locations are rejected. The initial builder attempt failed before output because ObjectReader is unhashable; mapping overrides by loaded-object identity corrected that implementation issue. The final candidate and evidence use the corrected recipe.

Next runtime work: verify the shipped Mono's file-path behavior before accepting the secret-scene separator patch, and verify phase-one gameplay/startup with the disabled hint in the isolated QA app. Do not resume translation merely because candidate serialization checks pass.
