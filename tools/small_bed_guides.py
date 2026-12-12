"""Build printer-specific assembly previews, per-layer lists and the nesting-seat section."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src/overstack'))
from build_print_profiles import canonical_recipes,recipes
from build_variants import scene
from stack_seat import DEPTH, PLAY
from geometry import box,intersection,move,np,trimesh
OUT=ROOT/'output/small-illustrations';OUT.mkdir(exist_ok=True)
jobs=[]

def guide_for(key,parents,rows,group):
    folder=ROOT/'models'/group/key
    folder.mkdir(parents=True,exist_ok=True)
    if group=='h-series':
        (folder/'parts.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
    label='256 mm' if group=='256' else 'H2S / H2C / H3C'
    original={r['id']:r for r in parents};assembled={};display={}
    guide=['# '+key+' · '+label,'','先将同编号的前段 a 与后段 b 错开高度，对准燕尾后竖直合拢。图中前段为青色，后段为浅灰色。J 是整根横梁。','',
           'Match the number, align the front (a) and rear (b) tails, then lower one section into the other. Front sections are teal and rear sections light grey. J identifies a one-piece beam.','',
           '![拆件图 / Cut parts](preview.png)','','[装配模型 / Assembly](layer-assembly.glb)','','| 打印编号 / Print ID | 装配编号 / Assembly ID | STL |','| --- | --- | --- |']
    if group=='h-series' and key.endswith('drawer-layer'):
        guide[2:5]=['前后横梁 J 各为整件，平放打印。隔板的两端定位舌对准横梁槽后竖直下放。' if key.endswith('/2-drawer-layer') else '前后横梁 J 各为整件，平放打印。图中 NC09 是青色前半，NC10 是浅灰后半。','',
                    'Print both J beams flat in one piece each. Lower the divider tabs into the beam sockets.' if key.endswith('/2-drawer-layer') else 'Print both J beams flat in one piece each. NC09 is teal and NC10 is light grey.']
    if key.endswith('drawer-layer') and (group=='256' or key.endswith('/1-drawer-layer')):
        names='NC09 / NC10' if key.endswith('/1-drawer-layer') else 'a / b'
        guide[6:6]=[f'{names} · 后半放平，前半从上方落入。两侧燕尾和底板搭边同时对齐，避免水平硬推。','',
                    'Lay the rear half flat. Lower the front vertically, aligning the wall tails and overlapping floor together.','']
    for row in rows:
        ident=row['id'];ids=row.get('parent_ids',[ident]);parent=original[ids[0]]
        off=parent.get('offset_mm',[0,0,0])
        mesh=move(trimesh.load_mesh(ROOT/row['file']),off);assembled[ident]=mesh
        src=Path(parent['file']).stem
        x=mesh.centroid[0];width=399 if key.startswith('ams2pro/') else 495
        dx=(-42 if x<width/2 else 42) if 'end_' in src else 0
        dy=(-40 if 'front_beam' in src else 38 if 'rear_beam' in src else -48 if '_drawer_' in '_'+src else 0)
        dz=0
        style='body'
        if 'parent_ids' in row and len(ids)==1:
            front=ident.endswith('a');dy+=-28 if front else 28;dz=9 if front else 0;style='front' if front else 'rear'
        if key=='ams2pro/1-drawer-layer' and ident in ('NC09','NC10'):
            dy+=-28 if ident=='NC09' else 28
            dz=9 if ident=='NC09' else 0
            style='front' if ident=='NC09' else 'rear'
        if key=='ams2pro-ht/06-device-top':
            if ids==['F01']:dx=-22
            if ident in ('F02','F05'):
                dy=-28 if ident=='F02' else 28;style='front' if ident=='F02' else 'rear'
        if 'lock' in src:dy+=58;style='key'
        shown=move(mesh,[dx,dy,dz]);display[ident+'__'+style]=shown
        import os
        link=os.path.relpath(ROOT/row.get('print_file',row['file']),folder)
        guide.append(f"| {ident} | {', '.join(ids)} | [{Path(link).name}]({link}) |")
    (folder/'README.md').write_text('\n'.join(guide)+'\n')
    scene(assembled).export(folder/'layer-assembly.glb')
    assert set(trimesh.load(folder/'layer-assembly.glb').graph.nodes_geometry)==set(assembled)
    tag=('h-' if group=='h-series' else '')+key.replace('/','-');path=OUT/(tag+'.glb');scene(display).export(path)
    vertices=np.vstack([p.vertices for p in display.values()]);target=(vertices.min(axis=0)+vertices.max(axis=0))/2
    az,el=np.radians([-62,35]);forward=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])
    right=np.cross(-forward,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,-forward)
    coords=vertices-target;half=max(np.ptp(coords@up)/2,np.ptp(coords@right)/3)*1.12
    jobs.append({'key':tag,'scene':str(path),'image':str(folder/'preview.png'),'width':1050,'height':700,
                 'split_colors':True,'camera':{'position':(target+forward*1600).tolist(),'target':target.tolist(),
                                              'up':[0,0,1],'orthographicHalfHeight':float(half)}})
large=dict(recipes('h2s'))
for key,parents in canonical_recipes():
    if not key.startswith(('ams2pro/','ams2pro-ht/')):continue
    guide_for(key,parents,json.loads((ROOT/'models/256'/key/'parts.json').read_text()),'256')
    if large[key]!=parents:
        guide_for(key,parents,large[key],'h-series')
(OUT/'jobs.json').write_text(json.dumps(jobs,indent=2))

# Section the production end and F02 perpendicular to the long side.
parts=ROOT/'models/ams2pro+ht/06-device-top/parts'
upper=trimesh.load_mesh(next(parts.glob('F02-*.stl')))
lower=move(trimesh.load_mesh(ROOT/'models/common/end_right_60_plain.stl'),[0,0,-60])
crop=box(487,69.9,-1.65,8.2,.2,4.30)

im=Image.new('RGB',(1400,640),'#f8f8f4')
draw=ImageDraw.Draw(im)
def font(size):
    return ImageFont.truetype('/System/Library/Fonts/STHeiti Light.ttc',size)

def section(mesh,ox,oy,lift,color):
    clipped=intersection(mesh,crop)
    cross=clipped.section(plane_origin=[0,70,0],plane_normal=[0,1,0])
    for loop in cross.discrete:
        points=[(ox+(495-x)*60,oy-(z+lift)*60) for x,y,z in loop]
        draw.polygon(points,fill=color,outline='#264747',width=2)

ink='#203b3a'
draw.text((56,28),'45° 层间凹座',font=font(44),fill=ink)
draw.text((58,92),f'下层凹深 {DEPTH:g} mm    ·    单侧水平间隙 {PLAY:.2f} mm    ·    HT 侧 CAD 剖面',font=font(25),fill='#42645e')
for origin,lift,title in [(90,1.4,'对准斜边 / Align'),(793,0,'落到底 / Seated')]:
    section(lower,origin,434,0,'#a9b4ae')
    section(upper,origin,434,lift,'#7bb2a9')
    draw.text((origin,562),title,font=font(28),fill=ink)
draw.line([(686,196),(686,548)],fill='#ccdad3',width=2)
im.save(ROOT/'docs/images/stack-seat-section.png')

sample=ROOT/'models/256/fit-check/stack-seat'
rows=json.loads((sample/'parts.json').read_text())
scene({r['id']:trimesh.load_mesh(ROOT/r['file']) for r in rows}).export(sample/'layer-assembly.glb')
