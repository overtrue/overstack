"""Check the exported HT top against the original left half, rear key and end frames."""
from pathlib import Path
import json,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src/overstack'))
from geometry import box,cut,intersection,mirror_x,move,np,overlap,trimesh,union,xz_extrude
from shapely import LineString,Polygon,box as rectangle,union_all
from shapely.affinity import translate
from surfaces import top_parts


folder=ROOT/'models/ams2pro+ht/06-device-top/parts'
pieces={p.name[:3]:trimesh.load_mesh(p) for p in folder.glob('*.stl')}
assert set(pieces)=={f'F{i:02d}' for i in range(1,6)}
left,front,key,rear=[pieces[k] for k in ('F01','F02','F04','F05')]
original_left,blank=top_parts()
assert cut(left,original_left).volume<.02 and cut(original_left,left).volume<.02
right=union([front,rear])
assert cut(right,blank).volume<.02,'new material enters an original device or interface clearance'
for section in (front,rear):
    assert np.isclose(section.bounds[0,2],0) and section.extents[2]<=26.001
    planar=(section.face_normals[:,2]<-.99999)&(section.triangles_center[:,2]<.001)
    assert section.area_faces[planar].sum()>(8600 if section is front else 9000),'insufficient flat first-layer contact'
for z in np.arange(0,28,.5):assert overlap(move(front,[0,0,z]),rear)<.01,('rail join',z)
for direction in [[0,-1,0],[-1,0,0],[1,0,0]]:
    assert overlap(move(front,direction),rear)>1,'rail tails do not hold in plane'

# Probe the exported faces on both sides of each head. Measure each rail on
# its own: the inner stop can otherwise conceal excessive play in the outer.
def rail_section(mesh,z):
    section=mesh.section(plane_normal=[0,0,1],plane_origin=[0,0,z])
    return union_all([Polygon(loop[:,:2]) for loop in section.discrete])


for ids,region,datum,probes in [
        (('HT05','HT06'),box(478,153,-.1,18,32,27),166.3,[(483,8),(494,8),(494,24)]),
        (('HT07','HT08'),box(355,108,-.1,28,22,27),115.3,[(359,8),(374,8),(359,15)])]:
    rail=[intersection(part,region) for part in (front,rear)]
    for ident,actual in zip(ids,rail):
        coupon=trimesh.load_mesh(next((ROOT/'models/fit-check').glob(ident+'-*.stl')))
        assert cut(actual,coupon).volume+cut(coupon,actual).volume<.002,(ident,'coupon differs from rail')
    for x,z in probes:
        line=LineString([(x,datum-2),(x,datum+2)])
        cuts=[rail_section(part,z).intersection(line) for part in rail]
        assert np.allclose([cuts[0].bounds[3],cuts[1].bounds[1]],datum,atol=.001,rtol=0),(ids,x,z,'open shoulder')
    # A normal sightline through the joint must hit either the top contour
    # or the rear shelf at the middle of the second printed layer.
    visible=rail_section(rail[0],3.)
    ledge=rail_section(rail[1],.3)
    xmin,xmax=rail[0].bounds[:,0]
    zone=rectangle(xmin+.4,datum-1.5,xmax-.4,datum+8.7)
    for dx in (-.18,0,.18):
        for dy in (-.15,0):
            covered=translate(visible,xoff=dx,yoff=dy).union(ledge)
            assert zone.difference(covered).area<.0001,(ids,dx,dy,'daylight through seam')
    for dx in (-.15,0,.15):
        for dz in (0,.4,2,8,16,27):
            assert overlap(move(rail[0],[dx,-.14,dz]),rail[1])<.001,(ids,dx,dz,'blocked vertical path')
        assert overlap(move(rail[0],[dx,-.17,0]),rail[1])>.025,(ids,dx,'excess pull-apart travel')
print('PASS: both lands meet, stops engage between 0.14 and 0.17 mm, both seam projections are closed at full play, four full-height coupons match production')
for dx in [-40,-20,-5,0]:assert overlap(move(left,[dx,20,0]),right)<.02
for y in np.arange(0,20.5,.5):assert overlap(move(left,[0,y,0]),right)<.02
for region in [box(240,0,-1,20,30,35),box(240,260,-1,20,30,35)]:
    a,b=intersection(left,region),intersection(right,region)
    for d in [[-1.5,0,0],[0,0,1],[0,0,-1]]:assert overlap(move(a,d),b)>.1,'old F01 lost capture'
# Compare exported solids by translation alone, like moving a printed part
# across the frame. Keep both assembly position IDs and a single print shape.
common=trimesh.load_mesh(ROOT/'models/common/lock_left.stl')
wide=ROOT/'models/ams2pro+ht'
keys=[wide/r['packaged_file'] for r in json.loads((wide/'parts.json').read_text())
      if 'layer_lock' in r['name'] or r['name'].startswith('top_rear_lock')]
keys.extend([ROOT/'models/common/lock_right.stl',ROOT/'models/fit-check/HT03-rear-key.stl'])
for path in keys:
    other=trimesh.load_mesh(path)
    aligned=move(common,other.bounds.mean(axis=0)-common.bounds.mean(axis=0))
    assert cut(aligned,other).volume+cut(other,aligned).volume<.002,(path,'different rear key')
for h in (40,60):
    for style in ('plain','pegboard'):
        for hand,section in [('left',left),('right',rear)]:
            end=move(trimesh.load_mesh(ROOT/'models/common'/f'end_{hand}_{h}_{style}.stl'),[0,0,-h])
            for z in [0,.3,1,3,8,28]:
                assert overlap(end,move(section,[0,0,z]))<.02
            for printed in (pieces['F03'],key):
                pos=[38 if hand=='left' else 457,284,0]
                seated=move(printed,pos-printed.bounds.mean(axis=0))
                for angle in (0,np.pi):
                    rotated=seated.copy()
                    rotated.apply_transform(trimesh.transformations.rotation_matrix(angle,[0,1,0],point=pos))
                    for y in (0,.5,1,3,6,9,12):
                        sliding=move(rotated,[0,y,0])
                        assert overlap(sliding,end)<.01 and overlap(sliding,section)<.01
                    assert overlap(rotated,move(end,[0,0,-.8]))>.1
                    assert overlap(rotated,move(section,[0,0,.8]))>.1
# The waist and retaining shoulders must match the standard 0.35 mm clearance.
# Only the ceiling above the upper end is relieved for bed-flat printing.
key_face=union_all([Polygon(t[:,[0,2]]) for t in key.triangles[key.face_normals[:,1]>.999]])
opening=xz_extrude(key_face.buffer(.35,join_style='mitre'),281,6)
mouth=box(449,281,0,16,6,8.35)
expected=cut(mouth,opening)
actual=intersection(mouth,rear)
assert cut(expected,actual).volume+cut(actual,expected).volume<.005,'F05 seat differs from the common key'
centres=rear.triangles_center
roof=(abs(centres[:,0]-457)<7)&(centres[:,1]>281)&(centres[:,2]>8.35)&(rear.face_normals[:,2]<-.01)
normals=rear.face_normals[roof]
slopes=normals[normals[:,2]>-.99]
assert len(slopes) and np.allclose(abs(slopes[:,0]),-slopes[:,2],atol=.001),'rear pocket roof slopes'
crown=rear.triangles[roof][normals[:,2]<-.99]
assert np.isclose(np.ptp(crown[:,:,0]),1.5,atol=.005),'F05 roof bridge'
assert np.isclose(crown[:,:,2].max(),13.95,atol=.005),'F05 roof height'
cover=box(450.66,281.01,13.96,12.68,5.98,2.03)
assert cut(cover,rear).volume<.005,'loss of material above rear socket'
print('PASS: flat bed contact, recessed seat and rail joints, one reversible rear key in both slots, 40/60 mm plain and pegboard ends, 45-degree roof, 1.5 mm bridge')
