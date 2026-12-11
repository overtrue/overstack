"""Straight-grid common ends: 5 x 15 mm slots, R2.5, 5 mm panel.

40 mm horizontal / 20 mm vertical pitch; rows align across stacked layers.
PETG/FDM 0.4 mm nozzle, 0.2 mm layer. Hook fit and load need a printed coupon.
"""
from geometry import *
from shapely.geometry import LineString


def yz_extrude(profile,x,depth):
    m=extrude(profile,0,depth)
    m.apply_transform(np.array([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]],float))
    return m


def slot_centers(H):
    if H not in (40,60):raise ValueError('Common ends have 40 or 60 mm height')
    return [(y,z) for z in range(10,H,20) for y in np.arange(43.5,244,40)]


def end(module,right=False):
    H=module['height'];original=mirror_x(module['ends'][1]) if right else module['ends'][0]
    # Recess behind the outer panel, avoiding seating surfaces, rear locks and
    # inner dovetails. The open end cavity gives hooks over 20 mm rear clearance.
    recess=rectangle(27,2,260,H-2).buffer(2,quad_segs=12)
    m=cut(original,yz_extrude(recess,5,25))
    for y,z in slot_centers(H):
        slot=LineString([(y,z-5),(y,z+5)]).buffer(2.5,quad_segs=16)
        m=cut(m,yz_extrude(slot,-.1,5.2))
        assert overlap(m,box(5.1,y-3,z-8,20,6,16))<.01,('hook rear clearance',H,y,z)
    assert m.is_volume and len(m.split())==1
    # All material changed lies in the side panel; connection regions are exact.
    protected=[box(35,-1,-4,26,289,H+5),box(-1,-1,-4,62,25,H+5),box(-1,263,-4,62,25,H+5)]
    for region in protected:
        assert abs(intersection(original,region).volume-intersection(m,region).volume)<.01
    return mirror_x(m) if right else m


def coupon():
    profile=rectangle(3,3,77,77).buffer(3,quad_segs=12)
    panel=extrude(profile,0,5)
    for x,y in [(x,y) for x in (20,60) for y in (20,40,60)]:
        hole=LineString([(x,y-5),(x,y+5)]).buffer(2.5,quad_segs=16)
        panel=cut(panel,extrude(hole,-.1,5.2))
    return panel
