"""Recognize phase-I counter and player grid position across idle sprite poses."""
HEAD_BOX=(450,632,504,662)
# Native board cells are about66.7px. A quarter-cell tolerance admits idle
# sprite/pivot motion while excluding an adjacent tile; keep counter delta<14.
POSITION_TOLERANCE=16

def head_marker(image):
    if image.size!=(1280,776):raise ValueError('Native1280x776 viewport required')
    pixels=image.convert('RGB').load();x0,y0,x1,y1=HEAD_BOX
    points=[(x,y) for y in range(y0,y1) for x in range(x0,x1)
            if min(pixels[x,y])>175 and max(pixels[x,y])-min(pixels[x,y])<55]
    return {'pixels':len(points),'x':sum(p[0] for p in points)/len(points) if points else 0,
            'y':sum(p[1] for p in points)/len(points) if points else 0}

def markers_match(actual,reference):
    return (actual['pixels']>100 and reference['pixels']>100 and
            .65<actual['pixels']/reference['pixels']<1.5 and
            abs(actual['x']-reference['x'])<=POSITION_TOLERANCE and
            abs(actual['y']-reference['y'])<=POSITION_TOLERANCE)

def phase_i_readiness(image,reference,counter_delta):
    actual,expected=head_marker(image),head_marker(reference)
    return {'ready':counter_delta<14 and markers_match(actual,expected),
            'counterDelta':counter_delta,'playerHead':actual,'referenceHead':expected,
            'positionTolerancePx':POSITION_TOLERANCE,'nativeCellSizePx':66.7}
