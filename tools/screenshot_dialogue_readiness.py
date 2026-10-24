"""Require the native dialogue prompt and visible body before route input."""

# These route states use GoalSprite's ordinary dialogue consumer, rather than
# its choice/menu/puzzle consumer. The engine sets the full Text value and its
# textChange animation before waitingForInput; background artwork appears earlier.
DIALOGUE_STEPS = frozenset([
    0, 1, 5, 6, 7, 8, 9, 10, 14, 19, 21, 22, 27, 30, 38, 42, 52, 55,
    61, 62, 63, 64, 70, 71, 72, 73, 74, 75, 76, 77, 81, 82, 83, 84,
])


class ReadinessLatch:
    """Wait for a persistent prompt beyond the engine's 0.2s input-enable wait."""
    def __init__(self):
        self.since = None

    def observe(self, ready, now):
        if not ready:
            self.since = None
            return False
        if self.since is None:
            self.since = now
        return now - self.since >= .35


def identity_crops(crops):
    """The animated prompt's phase is not a persistent scene-identity marker."""
    result = [c for c in crops if not (c[0] >= 615 and c[1] >= 670 and
              c[0]+c[2] <= 665 and c[1]+c[3] <= 696)]
    if not result:
        raise ValueError('A non-prompt scene identity crop is required')
    return result


def advance_ready(score, identity_score, readiness, latch, now):
    if readiness is None:
        return score < 14
    stable = latch.observe(identity_score < 14 and readiness['ready'], now)
    return score < 14 and stable


def dialogue_readiness(image):
    if image.size != (1280, 776):
        raise ValueError('Dialogue readiness requires the native 1280x776 viewport')
    pixels = image.convert('RGB').load()
    prompt_pixels = sum(
        r > 120 and r > g * 1.6 and r > b * 1.3
        for y in range(670, 696) for x in range(615, 665)
        for r, g, b in [pixels[x, y]])
    body_pixels = sum(
        min(rgb) > 130 and max(rgb) - min(rgb) < 50
        for y in range(580, 650, 2) for x in range(200, 1080, 2)
        for rgb in [pixels[x, y]])
    # Bounds are pinned to the native eye-shaped continuation prompt. The
    # selected menu's long red border has about 200 pixels in this rectangle;
    # the observed dialogue prompt has 116-126. Artwork alone has zero.
    return {'ready': 80 <= prompt_pixels <= 170 and body_pixels >= 25,
            'promptPixels': prompt_pixels, 'visibleBodyPixels': body_pixels}
