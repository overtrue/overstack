"""Test both production cutting lists in assembly coordinates, including the seating surfaces."""
import sys
from itertools import product
from pathlib import Path
from shapely import polygons,union_all,box as window
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src/overstack'))
from geometry import box,cut,extrude,intersection,mirror_x,move,np,overlap,trimesh,union
from stack_seat import DEPTH, RIM, PLAY
from shapely.geometry import LineString, MultiLineString
from build_print_profiles import canonical_recipes,recipes


def mesh(row):return trimesh.load_mesh(ROOT/row['file'])


def geometry(p):
    assert p.is_volume and p.is_watertight and len(p.split())==1


def projection(p):
    triangles=p.triangles[p.face_normals[:,2]>.001,:,:2]
    return union_all(polygons(triangles),grid_size=.00001)


def check_layers(printer):
    profiles=dict(recipes(printer))
    total=0
    for key,parents in canonical_recipes():
        if not key.startswith(('ams2pro/','ams2pro-ht/')):continue
        rows=profiles[key]
        original={r['id']:r for r in parents};pieces={}
        assert {i for row in rows for i in row.get('parent_ids',[row['id']])}==set(original),(key,'coverage')
        for row in rows:
            p=mesh(row);geometry(p);ident=row['id'];ids=row.get('parent_ids',[ident])
            if len(ids)==1 and ident!=ids[0]:
                parent=mesh(original[ids[0]])
                if 'end_left' in original[ids[0]]['file'] or 'end_right' in original[ids[0]]['file']:
                    assert np.allclose(row['print_rotation'][2],[0,0,1]),(key,ident,'seat must face up')
                    assert bearing_area(p,0,-1).area>4000,(key,ident,'flat base area')
                assert cut(p,parent).volume<.035,(key,ident,'outside functional geometry')
                if ident.endswith('a') and '_drawer_' in ('_'+Path(original[ids[0]]['file']).stem):
                    back=next(r for r in rows if r['id']==ids[0]+'b')
                    other=mesh(back);lo,hi=parent.bounds;y=(lo[1]+hi[1])/2
                    band=box(lo[0]+6.5,y-1,8.49,hi[0]-lo[0]-13,13,2.02)
                    cover=projection(intersection(p,band)).union(projection(intersection(other,band)))
                    query=window(lo[0]+6.51,y-.99,hi[0]-.01-6.5,y+11.99)
                    assert query.difference(cover).area<.01,(key,ident,'open floor seam')
            offset=original[ids[0]].get('offset_mm',[0,0,0])
            if key.startswith('ams2pro/') and ident=='KEY-right':offset=[-96,0,0]
            pieces[ident]=move(p,offset)
        pairs=0
        for i,(aid,a) in enumerate(pieces.items()):
            for bid,b in list(pieces.items())[i+1:]:
                assert overlap(a,b)<.035,(key,aid,bid,'assembly collision')
                pairs+=1
        total+=pairs
        print(key,len(rows),'pieces,',pairs,'pairs',flush=True)
    return total


def section_edges(mesh,z):
    section=mesh.section(plane_normal=[0,0,1],plane_origin=[0,0,z])
    assert section is not None,z
    return MultiLineString([loop[:,:2] for loop in section.discrete])


def read_edge(edges,start,direction):
    start=np.array(start);direction=np.array(direction)
    line=LineString([start-.25*direction,start+4*direction])
    crossings=edges.intersection(line)
    pts=list(crossings.geoms) if crossings.geom_type=='MultiPoint' else [crossings]
    return sorted(round(float((np.array(p.coords[0])-start)@direction),4) for p in pts)


def check_section(mesh,height):
    # Intersect actual STL cross-sections on a side, both returns and the curved corner.
    unit=1/np.sqrt(2);corner=15-15*unit
    probes=[((0,82),(1,0)),((20,0),(0,1)),((20,287),(0,-1)),((corner,corner),(unit,unit))]
    for z in (.25,.75,1.25):
        bottom,top=section_edges(mesh,z),section_edges(mesh,height+z)
        for start,direction in probes:
            assert np.isclose(read_edge(top,start,direction)[-1],RIM+DEPTH-z,atol=.016),(height,z,start,'upper recess')
            assert np.isclose(read_edge(bottom,start,direction)[0],RIM+DEPTH+PLAY-z,atol=.016),(height,z,start,'bottom bevel')
    # The toolhead can lay the first layer on a single level across the flat base.
    assert np.allclose(mesh.bounds[:,2],[0,height+DEPTH],atol=.001)
    former=box(9,9,height-3,1,1,2.99)
    assert cut(former,mesh).volume<.001,'an obsolete locating hole remains'


def bearing_area(mesh,z,normal):
    flat=(mesh.face_normals[:,2]*normal>.9999)&(abs(mesh.triangles_center[:,2]-z)<.001)
    return union_all(polygons(mesh.triangles[flat,:,:2]),grid_size=.00001)


def check_seats():
    root=ROOT/'models/common'
    ends={}
    for h in (40,60):
        for hand in ('left','right'):
            for style in ('plain','pegboard'):
                end=trimesh.load_mesh(root/f'end_{hand}_{h}_{style}.stl')
                ends[h,hand,style]=end
                local=mirror_x(end) if hand=='right' else end
                check_section(local,h)
                if style=='pegboard':
                    for y in np.arange(43.5,244,40):
                        # 0.8 mm of actual skin between the closed underside shoulder and the first slot.
                        skin=box(.04,y-.09,1.70,.86,.18,.80)
                        assert cut(skin,local).volume<.00005,('pegboard skin',h,hand,y)
                        for z in range(10,h,20):
                            assert overlap(box(5.1,y-3,z-8,20,6,16),local)<.02
    for width in (399,495):
        for h in (40,60):
            for H in (40,60):
                for lower_style,upper_style in product(('plain','pegboard'),repeat=2):
                    lower=[];upper=[]
                    for hand in ('left','right'):
                        dx=width-495 if hand=='right' else 0
                        a=move(ends[h,hand,lower_style],[dx,0,-h])
                        b=move(ends[H,hand,upper_style],[dx,0,0])
                        assert bearing_area(a,0,1).intersection(bearing_area(b,0,-1)).area>3000
                        lower.append(a);upper.append(b)
                    for gap in (0,.2,.8,DEPTH,3):
                        assert sum(overlap(a,move(b,[0,0,gap])) for a,b in zip(lower,upper))<.025
                    for direction in ([1,0],[-1,0],[0,1],[0,-1]):
                        for d in (.27,.65):
                            offset=[d*direction[0],d*direction[1],0]
                            v=sum(overlap(a,move(b,offset)) for a,b in zip(lower,upper))
                            passes=v<.025 if d<PLAY else v>1
                            assert passes,(width,h,H,lower_style,upper_style,direction,d,v)
    for width,paths in [(399,(ROOT/'models/ams2pro/device-top').glob('top_*.stl')),
                        (495,(ROOT/'models/ams2pro+ht/06-device-top/parts').glob('F0[125]-*.stl'))]:
        top=union([trimesh.load_mesh(p) for p in paths])
        for h in (40,60):
            for hand in ('left','right'):
                dx=width-495 if hand=='right' else 0
                end=move(ends[h,hand,'plain'],[dx,0,-h])
                assert bearing_area(end,0,1).intersection(bearing_area(top,0,-1)).area>1500
                assert overlap(end,top)<.015
    print('PASS: 45-degree recesses and bevels, clearance, lateral capture, flat bearing, pegboard skin, both heights and widths')


if __name__=='__main__':
    for printer in ('x2d','h2s'):
        print('PASS:',printer,check_layers(printer),'assembled part pairs')
    check_seats()
