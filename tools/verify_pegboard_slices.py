"""Check actual support paths in both pegboard skins, in assembly coordinates."""
import json,zipfile
from pathlib import Path
import numpy as np
from shapely import LineString,intersects,linestrings
from verify_stack_seat_slices import ROOT,paths
from pegboard import slot_centers


def check(printer,height,material):
    folder=ROOT/'print-profiles'/printer/'common'/f'pegboard-{height}'
    work=ROOT/'output'/folder.relative_to(ROOT)
    parts={r['id']:r for r in json.loads((folder/'manifest.json').read_text())['parts']}
    plates=json.loads((work/'assembly.json').read_text())['plates']
    seen=set()
    with zipfile.ZipFile(work/material/'sliced.3mf') as archive:
        for index,plate in enumerate(plates,1):
            data=archive.read(f'Metadata/plate_{index}.gcode')
            support=np.array([[[*a,z-.1],[*b,z-.1]] for feature,z,a,b in paths(data)
                              if feature.startswith(b'Support')])
            assert len(support),(printer,height,index,'no support positive control')
            for obj in plate['objects']:
                ident=Path(obj['path']).stem.split('-')[0]
                part=parts[ident];pose=np.array(part['assembly_to_print'])
                offset=128-np.array(part['bounds_mm'][:2])/2+[obj['pos_x'][0],obj['pos_y'][0]]
                local=(support-[*offset,0]-pose[:3,3])@pose[:3,:3]
                if ident.endswith('R'):local[:,:,0]=495-local[:,:,0]
                # Support must still reach the underside of the 12.7 mm rear pocket.
                x,y,z=local.reshape(-1,3).T
                assert ((x>31.65)&(x<44.35)&(y>281)&(y<287)&(z>7.5)&(z<8.35)).any(),(ident,'unsupported key pocket')
                skin=local[(local[:,:,0].max(axis=1)>0)&(local[:,:,0].min(axis=1)<5)]
                if len(skin):
                    strokes=linestrings(skin[:,:,1:])
                    for cy,cz in slot_centers(height):
                        bore=LineString([(cy,cz-5),(cy,cz+5)]).buffer(2.5)
                        assert not intersects(strokes,bore).any(),(printer,ident,cy,cz,'support in slot')
                seen.add(ident)
    assert seen=={f'G{height}L',f'G{height}R'}
    print('PASS',printer,height,material or 'basic','clear peg holes and supported key recesses',flush=True)


if __name__=='__main__':
    for printer in ('x2d','p2s'):
        for height in (40,60):
            for material in ('','matte'):check(printer,height,material)
