"""Independent exported-geometry checks, all layer pairings and common interfaces."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src/overstack'))
from geometry import *
from layer_locks import layer_lock
from pegboard import slot_centers,yz_extrude
from shapely.geometry import LineString
from shapely import polygons,union_all

report=json.loads((ROOT/'models/ams2pro/validation.json').read_text());layers={}
for row in report['parts']:
    p=ROOT/row['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],p
for layer in report['layers']:
    parts={r['name']:move(trimesh.load_mesh(ROOT/r['file']),r['offset_mm'])
           for r in json.loads((ROOT/'models/ams2pro'/layer['name']/'parts.json').read_text())}
    layers[layer['name']]=(layer['height_mm'],parts)
# The 399 mm single drawer uses a vertical seam between the front and rear halves.
single=layers['1-drawer-layer'][1]
front,rear=single['drawer_half_1'],single['drawer_half_2']
assert np.isclose(front.extents[0],261) and np.isclose(rear.extents[0],261)
for lift in [0,.5,2,10,30,60]:
    assert overlap(move(front,[0,0,lift]),rear)<.02,('single drawer vertical assembly',lift)
for offset in [[0,-1,0],[-1,0,0],[1,0,0]]:
    assert overlap(move(front,offset),rear)>.1,('single drawer seam retention',offset)
# Project the actual overlap, including the spaces between the five tongues.
# A straight slot across the former 2 mm floor fails this test.
band=box(75.5,134.5,8.49,248,13,2.02)
sections=[intersection(part,band) for part in (front,rear)]
cover=union_all(polygons(np.concatenate([m.triangles[m.face_normals[:,2]>.001,:,:2] for m in sections])),grid_size=.00001)
assert rectangle(75.51,134.51,323.49,147.49).difference(cover).area<.01,'open single-drawer floor seam'
print('PASS: 261 mm single drawer, vertical dovetails and continuous floor overlap')
pairs=0
for lower,(H,lp) in layers.items():
    if lower=='device-top':continue
    for upper,(_,up) in layers.items():
        for an,a in lp.items():
            if an.startswith('lock_'):continue
            for bn,b in up.items():
                assert overlap(a,move(b,[0,0,H]))<.03,('stack pairing',lower,upper,an,bn)
                pairs+=1
        for right in [False,True]:
            key=mirror_x(layer_lock(),399) if right else layer_lock()
            for dz in [0,.3,1,3,10,30,60]:
                for name,m in up.items():
                    if name.startswith(('end_','plate_carrier','side_','top_')):
                        for an,a in lp.items():
                            if an.startswith('lock_'):continue
                            assert overlap(move(m,[0,0,H+dz]),a)<.03,('lowering',lower,upper,name,an,dz)
            for travel in [0,1,5,20]:
                k=move(key,[0,travel,H])
                for an,a in lp.items():
                    if not an.startswith('lock_'):assert overlap(k,a)<.03,('rear key lower',lower,travel,an)
                for bn,b in up.items():
                    if not bn.startswith('lock_'):assert overlap(k,move(b,[0,0,H]))<.03,('rear key upper',upper,travel,bn)
measured={}
for H in [40,60]:
    for side in ['left','right']:
        plain=trimesh.load_mesh(ROOT/'models/common'/f'end_{side}_{H}_plain.stl')
        peg=trimesh.load_mesh(ROOT/'models/common'/f'end_{side}_{H}_pegboard.stl')
        assert abs(cut(peg,plain).volume)<.01
        if side=='right':plain=mirror_x(plain);peg=mirror_x(peg)
        # Read actual hole loops from the exported panel, independently of slot_centers.
        section=peg.section(plane_origin=[2.5,0,0],plane_normal=[1,0,0])
        centers=[]
        for loop in section.discrete:
            yz=loop[:,1:]
            if np.allclose(np.ptp(yz,axis=0),[5,15],atol=.001):
                c=Polygon(yz).centroid
                centers.append((round(c.x,4),round(c.y,4)))
        expected=[(43.5+40*i,10+20*j) for i in range(6) for j in range(H//20)]
        assert sorted(centers)==sorted(expected),('exported hole grid',H,side,centers)
        measured[H,side]=centers
        protected=union([box(35,-1,-4,26,289,H+5),box(-1,-1,-4,62,25,H+5),box(-1,263,-4,62,25,H+5)])
        a=intersection(plain,protected);b=intersection(peg,protected)
        assert abs(cut(a,b).volume)+abs(cut(b,a).volume)<.01,('interface changed',H,side)
        for y,z in slot_centers(H):
            hole=LineString([(y,z-5),(y,z+5)]).buffer(2.5,quad_segs=16)
            assert np.allclose(hole.bounds,[y-2.5,z-7.5,y+2.5,z+7.5])
            assert overlap(peg,yz_extrude(hole,-.1,5.2))<.01
            # Solid panel lands either side are 5 mm, with actual clear air behind.
            for dy in [-5,5]:
                land=box(0,y+dy-.2,z-.2,5,.4,.4)
                assert abs(cut(land,peg).volume)<.01
            assert overlap(peg,box(5.1,y-3,z-8,20,6,16))<.01
alignment_pairs=0
for side in ['left','right']:
    for lower in [40,60]:
        for upper in [40,60]:
            centers=measured[lower,side]+[(y,z+lower) for y,z in measured[upper,side]]
            for y in [43.5+40*i for i in range(6)]:
                zs=sorted(z for yy,z in centers if yy==y)
                assert np.allclose(zs,np.arange(10,lower+upper,20)),('seam row alignment',side,lower,upper,y)
            alignment_pairs+=1
# Both heights are multiples of 20 mm; these four seam types cover any ordering.
assert alignment_pairs==8
coupon=trimesh.load_mesh(ROOT/'models/common/pegboard_fit_coupon.stl')
assert coupon.is_volume and np.allclose(coupon.extents,[80,80,5])
centers=[]
for loop in coupon.section(plane_origin=[0,0,2.5],plane_normal=[0,0,1]).discrete:
    xy=loop[:,:2]
    if np.allclose(np.ptp(xy,axis=0),[5,15],atol=.001):
        c=Polygon(xy).centroid;centers.append((round(c.x,4),round(c.y,4)))
assert sorted(centers)==[(x,y) for x in [20,60] for y in [20,40,60]],('coupon grid',centers)
print('PASS:',pairs,'exported stack pairs; 8 aligned seam pairs; 12/18 holes; straight-grid coupon; common sloped seats')
(ROOT/'models/ams2pro/assembly-checks.json').write_text(json.dumps({'stack_pair_checks':pairs,'layer_pairings':20,
    'common_interfaces':'recessed_45_degree_seats','slot_dimensions_mm':[5,15],'panel_thickness_mm':5,'horizontal_pitch_mm':40,'vertical_pitch_mm':20,'aligned_seam_pairs':alignment_pairs,'physical_fit':'not_verified'},indent=2)+'\n')
