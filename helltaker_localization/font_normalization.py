"""Match donor cap height to the original face without discarding shaping tables."""
from io import BytesIO
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from . import core


def normalize_donor(target_bytes, donor_bytes, family):
    target, donor = TTFont(BytesIO(target_bytes)), TTFont(BytesIO(donor_bytes))
    target_upem, donor_upem = target['head'].unitsPerEm, donor['head'].unitsPerEm
    target_cap, donor_cap = target['OS/2'].sCapHeight, donor['OS/2'].sCapHeight
    core.require(target_cap > 0 and donor_cap > 0, 'Verified positive cap heights required')
    ratio = (target_cap / target_upem) / (donor_cap / donor_upem)
    new_upem = round(donor_upem * ratio)
    core.require(16 <= new_upem <= 16384, 'Normalized scaling exceeds supported font units')
    report = {'sourceSha256': core.sha(donor_bytes), 'targetSha256': core.sha(target_bytes),
              'targetCapHeight': target_cap, 'targetUnitsPerEm': target_upem,
              'donorCapHeight': donor_cap, 'donorUnitsPerEm': donor_upem,
              'requestedScale': ratio, 'actualScale': new_upem / donor_upem,
              'method': 'Scale all glyph outlines, advances and layout positioning tables together; '
                        'restore donor unitsPerEm so shaping uses the normalized proportions.'}
    if new_upem == donor_upem:
        report.update(changed=False, normalizedSha256=core.sha(donor_bytes), capErrorTargetUnits=0)
        return donor_bytes, report
    cmaps = [dict(t.cmap) for t in donor['cmap'].tables if t.isUnicode()]
    glyph_order = donor.getGlyphOrder()
    # Scaling only outlines would leave marks and cursive attachment anchors at
    # the old scale. fontTools scales GPOS, GDEF and font-wide metrics as well.
    scale_upem(donor, new_upem)
    donor['head'].unitsPerEm = donor_upem
    for record in donor['name'].names:
        value = {1: family, 3: family.replace(' ', '') + '-1', 4: family,
                 6: family.replace(' ', ''), 16: family}.get(record.nameID)
        if value is not None:
            record.string = value.encode(record.getEncoding())
    if 'DSIG' in donor:
        del donor['DSIG']
    donor.recalcTimestamp = False
    buffer = BytesIO()
    donor.save(buffer)
    payload = buffer.getvalue()
    checked = TTFont(BytesIO(payload))
    core.require(checked.getGlyphOrder() == glyph_order and
                 [t.cmap for t in checked['cmap'].tables if t.isUnicode()] == cmaps,
                 'Normalization changed glyph identity or character mapping')
    error = abs(checked['OS/2'].sCapHeight / donor_upem * target_upem - target_cap)
    core.require(error <= 2, 'Cap alignment exceeds rounding allowance')
    report.update(changed=True, normalizedSha256=core.sha(payload), capErrorTargetUnits=error)
    return payload, report
