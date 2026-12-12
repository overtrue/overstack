"""Match each printed first layer to its own plate, bed contact and planned XY placement."""
import json,zipfile,xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from print_profile_targets import TARGETS
from verify_stack_seat_slices import paths

ROOT=Path(__file__).resolve().parents[1]


def first_layer(archive,name):
    # Large drawer projects have hundreds of MB of toolpaths. Read one layer only.
    data=b''
    with archive.open(name) as stream:
        while data.count(b'; CHANGE_LAYER')<2:
            chunk=stream.read(512*1024)
            assert chunk,(name,'incomplete first layer')
            data+=chunk
    return data.split(b'; CHANGE_LAYER',2)[1]


def check(archive,report,layout):
    area=np.array(TARGETS[report['printer_key']]['area']).reshape(2,2)
    parts={p['id']+'-'+Path(p['source']).stem:p for p in report['parts']}
    slices=ET.fromstring(archive.read('Metadata/slice_info.config'))
    for plate,planned,record in zip(report['plates'],layout,slices.findall('plate'),strict=True):
        prefix='Metadata/plate_'+str(plate['number'])
        where=(archive.filename,plate['name'])
        info=json.loads(archive.read(prefix+'.json'))
        assert len(info['filament_ids'])==len(info['filament_colors'])==1 and not info['is_seq_print'],where
        placed={Path(obj['path']).stem:obj for obj in planned['objects']}
        names={o.get('identify_id'):o.get('name').removesuffix('_1') for o in record.findall('object')}
        assert sorted(names.values())==sorted(placed)==sorted(plate['objects']),where
        footprints={obj['name'].removesuffix('_1'):obj for obj in info['bbox_objects']}
        assert footprints.keys()==placed.keys(),(where,'missing footprint')
        for name,obj in footprints.items():
            # The slicer sections the first layer above Z=0, including small bevels.
            assert np.isclose(obj['area'],parts[name]['bed_contact_area_mm2'],rtol=.05,atol=2),(where,name,'contact')
        seen=set()
        for block in first_layer(archive,prefix+'.gcode').split(b'; OBJECT_ID: ')[1:]:
            name=names[block.split(b'\n',1)[0].decode()]
            outer=np.array([b for feature,_,a,b in paths(block) if feature==b'Outer wall'])
            if not len(outer):continue
            offset=[placed[name].get(axis,[0])[0] for axis in ('pos_x','pos_y')]
            center=area.mean(axis=0)+offset
            half=np.array(parts[name]['bounds_mm'][:2])/2
            assert np.all(np.abs(outer-center)<=half+.05),(where,name,'outer wall outside assigned position')
            assert b'; FEATURE: Brim' in block,(where,name,'missing brim')
            seen.add(name)
        assert seen==set(placed),(where,'no first-layer wall',set(placed)-seen)
    return len(layout),len(parts)


if __name__=='__main__':
    projects=plates=objects=0
    for manifest in sorted((ROOT/'print-profiles').glob('*/*/*/manifest.json')):
        report=json.loads(manifest.read_text())
        work=ROOT/'output'/manifest.parent.relative_to(ROOT)
        layout=json.loads((work/'assembly.json').read_text())['plates']
        for material in (['','matte'] if report['bed_group']=='256' else ['']):
            with zipfile.ZipFile(work/material/'sliced.3mf') as archive:
                n,m=check(archive,report,layout)
            projects+=1;plates+=n;objects+=m
    print('PASS:',projects,'slices,',plates,'plates,',objects,'first-layer footprints, outer walls and brims')
