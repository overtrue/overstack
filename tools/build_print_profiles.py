"""Build Bambu Studio project profiles from the published part manifests."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,zipfile,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src/overstack'))
from geometry import trimesh,np
from ht_top import print_rotation
from layer_locks import REAR_LOCK_FILE
from print_layout import orient_for_area,pack
from print_profile_targets import TARGETS
TARGET=TARGETS['x2d'];PRINTER_KEY='x2d'
STUDIO='/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'
OUT=ROOT/'print-profiles';WORK=ROOT/'output/print-profiles'
TOP_PROFILES=('ams2pro-ht/06-device-top','replacement/ht-top-right')

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def model_source_hashes():
    sources=[*sorted((ROOT/'src/overstack').glob('*.py')),ROOT/'tools/ht_layers.py',ROOT/'tools/package.py',
             ROOT/'tools/build.py',ROOT/'tools/build_variants.py',ROOT/'tools/build_fit_checks.py',ROOT/'tools/build_small_bed.py']
    return {str(p.relative_to(ROOT)):digest(p) for p in sources}

def model_source_digest():
    return hashlib.sha256(json.dumps(model_source_hashes(),sort_keys=True).encode()).hexdigest()

def canonical_recipes():
    spare_pair=[{'id':'KEY-'+side,'file':f'models/common/lock_{side}.stl','print_file':REAR_LOCK_FILE}
                for side in ('left','right')]
    yield 'fit-check/pegboard',[{'id':'FIT01','file':'models/common/pegboard_fit_coupon.stl'}]
    fit=ROOT/'models/fit-check/parts.json'
    if fit.exists():yield 'fit-check/interfaces',json.loads(fit.read_text())
    top_fit=ROOT/'models/fit-check/ht-top-parts.json'
    if top_fit.exists():yield 'fit-check/ht-top',json.loads(top_fit.read_text())
    rail_fit=ROOT/'models/fit-check/ht-rail-parts.json'
    if rail_fit.exists():yield 'fit-check/ht-rails',json.loads(rail_fit.read_text())
    for p in sorted((ROOT/'models/ams2pro').glob('*/parts.json')):
        rows=json.loads(p.read_text())
        if not any(r['name'].startswith('lock_') for r in rows):
            rows += [spare_pair[0],{**spare_pair[1],'offset_mm':[-96,0,0]}]
        yield 'ams2pro/'+p.parent.name,rows
    rows=json.loads((ROOT/'models/ams2pro+ht/parts.json').read_text())
    for layer in sorted({r['layer'] for r in rows}):
        group=[{'id':r['id'],'file':'models/ams2pro+ht/'+r['packaged_file'],
                **({'print_file':r['print_file']} if 'print_file' in r else {})} for r in rows if r['layer']==layer]
        slug=Path(next(r['packaged_file'] for r in rows if r['layer']==layer)).parts[0]
        if layer==0:group += spare_pair
        yield 'ams2pro-ht/'+slug,group
        if slug=='06-device-top':
            yield 'replacement/ht-top-right',[r for r in group if r['id'] in ('F02','F04','F05')]

def recipes(printer=None):
    small=printer is not None and TARGETS[printer]['group']=='256'
    for key,rows in canonical_recipes():
        if small and key.startswith(('ams2pro/','ams2pro-ht/')):
            rows=json.loads((ROOT/'models/256'/key/'parts.json').read_text())
        elif printer and key.endswith(('slot-plate-layer','drawer-layer')):
            # Use the proven front/back carrier cuts on H beds too: vertical
            # slots keep trees out of the stack. Compact beams fit in one piece.
            cuts=json.loads((ROOT/'models/256'/key/'parts.json').read_text())
            combined=[]
            for row in rows:
                name=Path(row['file']).stem
                if key.startswith('ams2pro/') and '_beam_' in name:
                    if name.endswith('_1'):
                        combined.append(next(r for r in cuts if r['id']==row['id']+'J'))
                elif 'plate_carrier_' in name or name.endswith(('cassette_plates_1','cassette_plates_2')):
                    pair=[r for r in cuts if r.get('parent_ids')==[row['id']]]
                    assert [r['id'] for r in pair]==[row['id']+suffix for suffix in 'ab']
                    if key=='ams2pro-ht/01-five-slot-plate-layer':
                        # Keep the grooves vertical. Turn the carriers into the
                        # strip left alongside the two full-length beams.
                        for r in pair:
                            r['print_rotation']=(np.array([[0,-1,0],[1,0,0],[0,0,1]])@r['print_rotation']).tolist()
                    combined.extend(pair)
                else:combined.append(row)
            rows=combined
        yield key,rows
    if small:
        for key in ['fit-check/stack-seat','fit-check/256-joints','common/pegboard-40','common/pegboard-60']:
            yield key,json.loads((ROOT/'models/256'/key/'parts.json').read_text())


def nested_layout(printer,key):
    return key in TOP_PROFILES or (key=='ams2pro/device-top' and printer in ('h2s','h3c')) or key.endswith(('slot-plate-layer','drawer-layer')) or TARGETS[printer]['group']=='256' and (
        key.startswith(('ams2pro/','ams2pro-ht/','common/')) or key in ('fit-check/256-joints','fit-check/stack-seat'))


def packing_options(printer,key):
    first=()
    if TARGETS[printer]['group']=='256':
        if key=='ams2pro-ht/04-double-drawer-layer':first=('_beam_',)
        if key=='ams2pro-ht/02-eight-slot-plate-layer':first=('cassette_plates_', 'side_bin_')
    return dict(top=nested_layout(printer,key),local_clearance=printer=='h2c' and key=='ams2pro/2-drawer-layer',
                tall_first=key=='ams2pro-ht/06-device-top',
                large_first=key in ('ams2pro-ht/01-five-slot-plate-layer','ams2pro/5-slot-plate-layer','ams2pro/8-slot-plate-layer'),
                priority=first)


def run(args,folder,log):
    result=subprocess.run([STUDIO,*args,'--outputdir',str(folder)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (folder/log).write_text(result.stdout)
    return result.returncode,result.stdout

def orient_for_target(mesh,source):
    # These thin drawer edges were manufacturing-checked at a 40-degree bed yaw.
    small_bed=TARGET['area'][2]-TARGET['area'][0]<=256 and TARGET['area'][3]-TARGET['area'][1]<=256
    yaw=40 if small_bed and '3drawers_drawer_' in source.stem else None
    # A whole compact beam fits alongside the end frames, parallel to them.
    if not small_bed and source.stem in ('NA05J','NA07J','NB05J','NB07J','ND06J','ND08J'):
        yaw=90
    if not small_bed and source.stem.startswith(('A03-','A04-')):
        yaw=90
    # Interleave the open sides of the two AMS-only frames on the wide beds.
    if TARGET in (TARGETS['h2s'],TARGETS['h3c']) and source.stem in ('top_1','top_2'):
        yaw=90
    # On the H2C use the depth alongside the drawers. The double takes
    # one half of each beam lengthwise, the triple fits all four that way.
    if TARGET==TARGETS['h2c'] and '_beam_' in source.stem:
        if '3drawers_' in source.stem or ('2drawers_' in source.stem and source.stem.endswith('_1')):
            yaw=90
    rotation=None
    if 'divider_' in source.stem:
        # The foot and both locating tabs now share one flat bed plane.
        rotation=([1,0,0],0)
    elif source.stem.endswith('cassette_plates_3'):
        rotation=([1,0,0],180)  # Keep support out of the spring clearance.
    if source.parent.parent.name=='06-device-top':
        rotation=print_rotation(source.stem.partition('-')[2])
    elif TARGET['group']=='h-series' and ('end_left' in source.stem or 'end_right' in source.stem):
        # The recessed frame has a broad, flat underside and its guide rim faces up.
        rotation=([1,0,0],0)
    return orient_for_area(mesh,TARGET['area'],TARGET['height'],preferred_yaw=yaw,rotation=rotation)


def build(key,rows,slice_project):
    dest=OUT/key;dest.mkdir(parents=True,exist_ok=True)
    work=WORK/key;work.mkdir(parents=True,exist_ok=True)
    project_name=PRINTER_KEY+'-04-petg.3mf'
    x0,y0,x1,y1=TARGET['area'];cx=(x0+x1)/2;cy=(y0+y1)/2
    report={'profile':key,'printer':TARGET['printer'],'nozzle_mm':.4,'material':'Bambu PETG Basic','bed':'Textured PEI Plate','layer_mm':.2,
            'end_style':'plain' if key.startswith('ams2pro') else None,'studio_version':'02.09.01.70','source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            'physical_fit':'not_verified','load_test':'not_verified','makerworld_ready':False,'parts':[],'status':'preparing'}
    report.update(printer_key=PRINTER_KEY,bed_group=TARGET['group'],printable_area_mm=TARGET['area'],build_height_mm=TARGET['height'],project_file=project_name,preset_directory=str((OUT/'presets').relative_to(ROOT)))
    report['model_source_hashes']=model_source_hashes()
    report['layout_source_hashes']={str(p.relative_to(ROOT)):digest(p) for p in [ROOT/'tools/print_layout.py',ROOT/'tools/build_print_profiles.py']}
    inputs=[];blockers=[]
    for r in rows:
        source=ROOT/r['file'];mesh=trimesh.load_mesh(source)
        if 'print_rotation' in r:
            t=np.eye(4);t[:3,:3]=r['print_rotation'];printed=mesh.copy();printed.apply_transform(t)
            shift=-printed.bounds[0];printed.apply_translation(shift);t[:3,3]=shift
            down=printed.face_normals[:,2]<-.707;elevated=printed.triangles_center[:,2]>.25
            overhang=float(printed.area_faces[down&elevated].sum());bed=float(printed.area_faces[down&~elevated].sum())
            pose={'assembly_to_print':t.tolist(),'bounds_mm':printed.extents.tolist(),'downward_area_mm2':overhang,
                  'bed_contact_area_mm2':bed,'supports_required':overhang>1,'brim_mm':3,'required_extruder_area_mm':[x1-x0,y1-y0]}
        else:
            try:printed,pose=orient_for_target(mesh,source)
            except AssertionError:
                blockers.append(r['id']+': no fitting planar orientation for '+PRINTER_KEY)
                report['parts'].append({'id':r['id'],'source':r['file'],'sha256':digest(source),'quantity':1});continue
        record={'id':r['id'],'source':r['file'],'sha256':digest(source),'quantity':1,**pose};report['parts'].append(record)
        if 'print_file' in r:
            # The BOM keeps the installed coordinates. Put the shared spare on
            # the plate for every rear-key position, including the fit coupons.
            print_source=ROOT/r['print_file']
            printed=trimesh.load_mesh(print_source)
            record.update(print_file=r['print_file'],print_sha256=digest(print_source))
            assert np.allclose(printed.extents,pose['bounds_mm'],atol=.0001) and abs(printed.bounds[0,2])<.0001,(key,r['id'],'print pose')
        if pose['bed_contact_area_mm2']<1 or np.any(printed.extents>np.array([x1-x0-6,y1-y0-6,TARGET['height']])):blockers.append(r['id']+': no planar bed contact or exceeds build height')
        printed.apply_translation([cx-printed.bounds.mean(axis=0)[0],cy-printed.bounds.mean(axis=0)[1],0]);path=work/(r['id']+'-'+source.stem+'.stl');printed.export(path);inputs.append(str(path))
    # Consume the published manufacturing findings instead of guessing by layer name.
    ht=key.startswith('ams2pro-ht/') or key in ('fit-check/ht-top','fit-check/ht-rails','replacement/ht-top-right')
    validation=ROOT/('models/ams2pro+ht/validation.json' if ht else 'models/ams2pro/printing.json')
    report['validation_source']={'file':str(validation.relative_to(ROOT)),'sha256':digest(validation)}
    for failure in json.loads(validation.read_text()).get('printing_failures',[]):
        if any(Path(r['file']).stem.endswith(failure['part']) for r in rows):
            blockers.append(failure['part']+': '+', '.join(sorted({e['code'] for e in failure['errors']})))
    if key in ('fit-check/interfaces','fit-check/ht-top','fit-check/ht-rails') and not blockers:
        checks=[]
        for path,r in zip(inputs,report['parts']):
            result=subprocess.run(['cad','stl','dfm',path,'--process','printing','--technology','fdm','--material','petg',
                '--build-volume',f"{x1-x0}x{y1-y0}x{TARGET['height']}",'--nozzle','.4','--layer-height','.2','--json'],capture_output=True,text=True)
            data=json.loads(result.stdout);checks.append({'id':r['id'],'source_sha256':r['sha256'],'status':data['status'],'findings':data['findings']})
            if data['status']!='ok':blockers.append(r['id']+': generic printing check failed')
        (dest/'printing-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    if blockers:
        for old in [dest/project_name,dest/'slice-info.xml',*dest.glob('plate_*.png')]:
            if old.exists():old.unlink()
        report.update(status='blocked',blockers=blockers);(dest/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(key,'BLOCKED',flush=True);return
    preset=OUT/'presets';process=json.loads((preset/'process.json').read_text())
    process.update(curr_bed_type='Textured PEI Plate',wall_loops='4',sparse_infill_density='20%',sparse_infill_pattern='gyroid',
                   enable_support='1' if any(r['supports_required'] for r in report['parts']) else '0',support_type='tree(auto)',brim_type='outer_only',brim_width='3')
    # Crown span is 5 mm. Retain tree support for the wider rear key recess.
    pegboard={}
    if key.startswith('common/pegboard-'):
        pegboard=dict(bridge_no_support='1',max_bridge_length='7',support_threshold_angle='12',
                      support_on_build_plate_only='1',support_remove_small_overhang='1')
        process.update(pegboard)
    (work/'process.json').write_text(json.dumps(process,indent=2))
    report['preset_hashes']={p.name:digest(p) for p in preset.glob('*.json')}
    report['process_overrides']={k:process[k] for k in ['curr_bed_type','wall_loops','sparse_infill_density','sparse_infill_pattern','enable_support','support_type','brim_type','brim_width']}
    report['process_overrides'].update(pegboard)
    options=packing_options(PRINTER_KEY,key)
    groups=pack(inputs,report['parts'],TARGET,**options)
    from check_print_layout import validate
    validate(groups,inputs,TARGET,top=options['top'],local_clearance=options['local_clearance'])
    identifiers={path:r['id'] for path,r in zip(inputs,report['parts'])}
    assembly={'plates':[{'plate_name':f'{i+1:02d} '+', '.join(identifiers[o['path']] for o in group),
        'need_arrange':False,'objects':group} for i,group in enumerate(groups)]}
    (work/'assembly.json').write_text(json.dumps(assembly,indent=2))
    project=work/'project.3mf'
    if project.exists():project.unlink()
    code,log=run(['--load-settings',str(preset/'printer.json')+';'+str(work/'process.json'),'--load-filaments',str(preset/'filament-1.json'),
                 '--load-assemble-list',str(work/'assembly.json'),'--orient','0','--export-3mf','project.3mf'],work,'build.log')
    if code or not project.exists():raise RuntimeError((key,log[-1800:]))
    with zipfile.ZipFile(project) as z:content={n:z.read(n) for n in z.namelist()}
    settings=json.loads(content['Metadata/project_settings.config'])
    # Studio CLI exports empty nozzle lists; let Studio reconstruct them from the machine preset.
    for field in ['extruder_nozzle_stats','extruder_ams_count']:
        if settings.get(field)==[]:settings.pop(field)
    content['Metadata/project_settings.config']=json.dumps(settings).encode()
    target=dest/project_name
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in content.items():z.writestr(n,b)
    plates=[{'number':i+1,'name':p['plate_name'],'objects':[Path(o['path']).stem for o in p['objects']]} for i,p in enumerate(assembly['plates'])]
    report.update(status='arranged',plates=plates,project_sha256=digest(target))
    (dest/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if slice_project:
        sliced=work/'sliced.3mf'
        if sliced.exists():sliced.unlink()
        code,log=run(['--slice','0','--export-3mf','sliced.3mf',str(target)],work,'slice.log')
        report['slice_exit_code']=code
        report['status']='slice_failed' if code or not (work/'sliced.3mf').exists() else 'sliced_not_printed'
        if report['status']=='slice_failed':report['slice_error']=log[-3000:]
        else:
            for old in dest.glob('plate_*.png'):old.unlink()
            with zipfile.ZipFile(work/'sliced.3mf') as z:
                for n in z.namelist():
                    if n.startswith('Metadata/plate_') and n.endswith('.png') and '_small' not in n and 'no_light' not in n:(dest/Path(n).name).write_bytes(z.read(n))
                report['gcode_files']=[n for n in z.namelist() if n.endswith('.gcode')]
                assert len(report['gcode_files'])==len(plates),(key,'missing plate G-code')
                info=ET.fromstring(z.read('Metadata/slice_info.config'))
                assert all(o.get('skipped')!='true' for o in info.findall('.//object'))
                # Use the slicer's regenerated thumbnails, not the earlier project thumbnails.
                for n in z.namelist():
                    if n.startswith('Metadata/') and n.endswith('.png'):content[n]=z.read(n)
                settings=json.loads(z.read('Metadata/project_settings.config'))
                content['Metadata/project_settings.config']=json.dumps(settings).encode()
                (dest/'slice-info.xml').write_bytes(z.read('Metadata/slice_info.config'))
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in content.items():z.writestr(n,b)
    report['project_sha256']=digest(target)
    (dest/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    comparison=dest/'layout-validation.json'
    if report['status']=='sliced_not_printed' and comparison.exists():
        from print_slice_metrics import metrics
        data=json.loads(comparison.read_text())
        data.update(after=metrics(work/'sliced.3mf'),after_project_sha256=report['project_sha256'])
        comparison.write_text(json.dumps(data,indent=2)+'\n')
    print(key,report['status'],len(plates),'plates',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--only');p.add_argument('--slice',action='store_true');p.add_argument('--printer',choices=TARGETS,default='x2d');a=p.parse_args()
    PRINTER_KEY=a.printer;TARGET=TARGETS[PRINTER_KEY]
    OUT=OUT/TARGET['folder'];WORK=WORK/TARGET['folder']
    WORK.mkdir(parents=True,exist_ok=True)
    version=subprocess.run([STUDIO,'--help'],cwd=WORK,capture_output=True,text=True).stdout
    if not version.startswith('BambuStudio-02.09.01.70:'):raise SystemExit('Studio version changed; refresh presets and revalidate before rebuilding.')
    for key,rows in recipes(PRINTER_KEY):
        if a.only and a.only not in key:continue
        build(key,rows,a.slice)
        if a.slice and TARGET['group']=='256' and json.loads((OUT/key/'manifest.json').read_text())['status']=='sliced_not_printed':
            from build_matte_profiles import build as build_matte
            build_matte(PRINTER_KEY,OUT/key)
