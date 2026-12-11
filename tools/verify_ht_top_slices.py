"""Check sliced rail contours and support around the HT seats, rails and keys."""
from collections import defaultdict
from pathlib import Path
import json
import zipfile
import numpy as np
from shapely import MultiLineString,Point,Polygon,box,intersects,linestrings
from print_profile_targets import TARGETS
from print_slice_metrics import metrics
from verify_stack_seat_slices import paths

ROOT=Path(__file__).resolve().parents[1]

def check(printer,project,archive,density):
    profile=Path(printer)/project
    work=ROOT/'output/print-profiles'/profile
    report=json.loads((ROOT/'print-profiles'/profile/'manifest.json').read_text())
    records={r['id']:r for r in report['parts']}
    paths=defaultdict(list)

    def record(plate,command,start,end):
        assert command in (b'G0',b'G1'),'arc support paths require an arc-aware contact check'
        paths[plate].append((start,end))

    result=metrics(work/archive,record,density=density)
    if project.startswith('replacement/'):
        assert 0<result['support_g']<1,(profile,archive,'support extrusion',result)
    plates=json.loads((work/'assembly.json').read_text())['plates']
    x0,y0,x1,y1=TARGETS[printer]['area'];centre=np.array([(x0+x1)/2,(y0+y1)/2])
    checked=set()
    for i,plate in enumerate(plates,1):
        extrusions=linestrings(np.asarray(paths[i]).reshape(-1,2,2))
        for obj in plate['objects']:
            part=Path(obj['path']).name.split('-')[0]
            if part not in ('F02','F03','F04','F05'):continue
            checked.add(part)
            row=records[part];matrix=np.array(row['assembly_to_print'])
            offset=centre-np.array(row['bounds_mm'][:2])/2+[obj.get('pos_x',[0])[0],obj.get('pos_y',[0])[0]]
            if part in ('F03','F04'):
                assert np.allclose(row['bounds_mm'],[12,16,5.3],atol=.001) and np.isclose(row['bed_contact_area_mm2'],162),(profile,part,'key not face-down')
                region=box(*offset,*(offset+row['bounds_mm'][:2])).buffer(.5)
                assert not intersects(extrusions,region).any(),(profile,archive,part,'support on connector')
                continue
            assert np.allclose(matrix[2,:3],[0,0,1]),(printer,part,'flat print pose')
            ymin,ymax=(0,22) if part=='F02' else (265,287)
            zones=[(473,ymin,495,ymax),(433,ymin,440,ymax),
                   (355,108,383,124),(479,159,495,175)]
            zones.append((491.8,22,495,154) if part=='F02' else (491.8,181,495,265))
            if part=='F05':zones.append((449,279,465,287))
            # The open F01 sliding joint still needs supports and is the positive control.
            for index,(x,y,xx,yy) in enumerate([*zones,(245,ymin,255,ymax)]):
                corners=np.array([[x,y,0,1],[xx,y,0,1],[xx,yy,0,1],[x,yy,0,1]])
                region=Polygon((corners@matrix.T)[:,:2]+offset).buffer(1)
                found=bool(intersects(extrusions,region).any())
                assert found==(index==len(zones)),(profile,archive,part,i,(x,y,xx,yy),'support contact',found)
    expected={'F02','F04','F05'}
    if not project.startswith('replacement/'):expected.add('F03')
    assert checked==expected,(profile,checked)


def check_rail_walls(printer,project,archive):
    folder=Path(printer)/project
    work=ROOT/'output/print-profiles'/folder
    rows={p['id']:p for p in json.loads((ROOT/'print-profiles'/folder/'manifest.json').read_text())['parts']}
    layout=json.loads((work/'assembly.json').read_text())['plates']
    rails={'F02':('inner','outer'),'F05':('inner','outer'),'HT05':('outer',),
           'HT06':('outer',),'HT07':('inner',),'HT08':('inner',)}
    centre=np.array(TARGETS[printer]['area']).reshape(2,2).mean(axis=0)
    heights=(.4,3.,8.,14.)
    seen=set()
    with zipfile.ZipFile(work/archive) as sliced:
        for i,plate in enumerate(layout,1):
            objects={Path(o['path']).stem.split('-')[0]:o for o in plate['objects']}
            selected=objects.keys() & rails.keys()
            if not selected:continue
            walls=defaultdict(list)
            for feature,z,start,end in paths(sliced.read(f'Metadata/plate_{i}.gcode')):
                if z>max(heights):break
                if z in heights and feature in (b'Outer wall',b'Overhang wall'):
                    walls[z].append((start,end))
            contours={z:MultiLineString(walls[z]) for z in heights}
            for ident in selected:
                row,obj=rows[ident],objects[ident]
                offset=centre-np.array(row['bounds_mm'][:2])/2+[obj['pos_x'][0],obj['pos_y'][0]]
                pose=np.array(row['assembly_to_print'])
                male=ident in ('F02','HT05','HT07')
                for rail in rails[ident]:
                    seen.add((ident,rail))
                    x,y,land,wing=(489.15,166.,493.5,2.07) if rail=='outer' else (366.2,115.,359.,4.65)
                    # Centreline of the 0.42 mm outer wall on both stop
                    # faces and the visible butt above the lead.
                    shoulder=y+4.55+(.21 if male else -.15-.21)
                    points=np.array([[land,y+.30+(-.21 if male else .21)],
                                     [x-wing,shoulder],[x+wing,shoulder]])
                    for xy in points@pose[:2,:2].T+pose[:2,3]+offset:
                        assert all(contours[z].distance(Point(xy))<.035 for z in heights[1:]),(folder,archive,ident,rail,xy)
                    # Layer two is sliced through z=0.30. Check the physical
                    # toolpaths for the overlap at the butt and far tip.
                    inset=(.85 if male else .65)*(1-.30/2)
                    centreline=-.21 if male else .21
                    low=np.array([[land,y+.30],[x,y+7.10+(0 if male else .30)]])
                    low[:,1]+=centreline-inset
                    for xy in low@pose[:2,:2].T+pose[:2,3]+offset:
                        assert contours[.4].distance(Point(xy))<.06,(folder,archive,ident,rail,'bed ledge',xy)
    expected={('HT05','outer'),('HT06','outer'),('HT07','inner'),('HT08','inner')} if project=='fit-check/ht-rails' else {
        (ident,rail) for ident in ('F02','F05') for rail in ('inner','outer')}
    assert seen==expected,(folder,seen)


if __name__=='__main__':
    for printer,target in TARGETS.items():
        materials=[('sliced.3mf',1.25)]
        if target['group']=='256':materials.append(('matte/sliced.3mf',1.37))
        for archive,density in materials:
            for project in ('replacement/ht-top-right','ams2pro-ht/06-device-top'):
                check(printer,project,archive,density)
                check_rail_walls(printer,project,archive)
            for project in ('fit-check/ht-top','fit-check/ht-rails'):
                sample=metrics(ROOT/'output/print-profiles'/printer/project/archive,density=density)
                assert sample['plate_count']==1 and sample['support_g']==0,(printer,archive,project,sample)
            check_rail_walls(printer,'fit-check/ht-rails',archive)
            print(printer,archive,'PASS: no support on seats, keys or rail contact zones. Both rail stops are present on coupons and full rails.',flush=True)
