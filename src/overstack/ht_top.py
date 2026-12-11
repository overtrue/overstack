"""Bed-flat AMS HT top sections, in assembly coordinates."""
from shapely import union_all
from geometry import Polygon, rectangle, box, cut, extrude, intersection, union, xz_extrude, mirror_x, np, trimesh
from layer_locks import pocket_profile


def print_rotation(name):
    if name in ('device_adapter_2','ht_top_rear'):return ([1,0,0],0)
    if name in ('top_rear_lock_1','top_rear_lock_2'):return ([1,0,0],90)
    return None


def rail_mask(socket):
    # Both straight faces meet at the datum of the first split F05. The head
    # shoulders control pull-apart travel independently of side clearance.
    cells=[rectangle(240,-2,500,115.30),rectangle(430,-2,500,166.30)]
    for x,y,neck,head,play in [(366.2,115,3.1,5.6,.20),(489.15,166,1.45,2.55,.24)]:
        side=play if socket else 0
        neck+=side
        stem=Polygon([(x-neck,y-1),(x+neck,y-1),
                      (x+neck+.22,y+6.8),(x-neck-.22,y+6.8)])
        half=head+side
        stop=y+4.55-(.15 if socket else 0)
        tip=y+7.10+(.30 if socket else 0)
        radius=.35
        cap=rectangle(x-half+radius,stop+radius,x+half-radius,tip-radius).buffer(radius,quad_segs=8)
        cells.extend((stem,cap))
    # The bottom of the socket overlaps the visible joint in plan. Both
    # surfaces slope so the tongue still drops in and prints on its flat base.
    # Leave an extra 0.20 mm on the bed side for first-layer spread.
    lead_height=2.
    inset=.65 if socket else .85
    mask=[extrude(union_all(cells),lead_height,28)]
    for cell in cells:
        lower=np.asarray(cell.buffer(-inset).exterior.coords)[:-1]
        upper=np.asarray(cell.exterior.coords)[:-1]
        mask.append(trimesh.convex.convex_hull(np.vstack([
            np.c_[lower,np.zeros(len(lower))],np.c_[upper,np.full(len(upper),lead_height)]])))
    return union(mask)


def right_top_parts(blank):
    # Keep the device step and the two original AMS-side sliding joints. The
    # ledges at z=0 transfer weight directly onto the layer below each rail.
    frame=intersection(blank,box(240,-1,0,260,289,27))
    front=intersection(frame,rail_mask(socket=False))
    rear=cut(frame,rail_mask(socket=True))
    # Provide a printable ceiling above the standard bowtie. Keep its waist
    # and both retaining shoulders intact. The two slopes are 45 degrees.
    xmin,_,xmax,seat=pocket_profile().bounds
    cx=(xmin+xmax)/2
    half_bridge=.75
    crown=seat+(xmax-cx)-half_bridge
    roof=Polygon([(xmin,seat-.1),(xmax,seat-.1),(xmax,seat),
                  (cx+half_bridge,crown),(cx-half_bridge,crown),(xmin,seat)])
    rear=cut(rear,mirror_x(xz_extrude(roof,281,7)))
    parts=[front,rear]
    assert all(part.is_volume and len(part.split())==1 for part in parts)
    return parts
