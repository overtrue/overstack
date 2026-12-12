"""Check packing against actual footprints and verify the AMS-only single-drawer layout."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src/overstack'))
from geometry import np,trimesh
from shapely.geometry import MultiPoint,box
from shapely.affinity import translate
from print_layout import orient_for_area,pack,top_footprints,top_bed_bounds
from print_profile_targets import TARGETS


def validate(groups,parts,target,*,top=False,local_clearance=False):
    area=box(*target['area']);seen=[]
    for group in groups:
        shapes=[]
        for obj in group:
            m=trimesh.load_mesh(obj['path'])
            dx=obj.get('pos_x',[0])[0];dy=obj.get('pos_y',[0])[0]
            bed,space=top_footprints(m,3,local_clearance=local_clearance) if top else (MultiPoint(m.vertices[:,:2]).convex_hull.buffer(3),)*2
            shape=translate(space,xoff=dx,yoff=dy)
            envelope=box(*top_bed_bounds(bed,space,target)) if top else bed
            assert area.buffer(.001).covers(translate(envelope,xoff=dx,yoff=dy)),('brim or support outside bed',obj['path'])
            assert all(not shape.intersects(other) for other in shapes),('overlapping brims',obj['path'])
            shapes.append(shape);seen.append(obj['path'])
    assert sorted(seen)==sorted(parts),'missing or duplicate objects'


def verify_recipe_sources(recipes):
    """Rebuild before certifying that an existing slice still matches revised CAD sources."""
    wide=ROOT/'models/ams2pro+ht'
    manifest=json.loads((wide/'parts.json').read_text())
    raw={wide/r['packaged_file']:Path('output/model')/r['file'] for r in manifest}
    sources={ROOT/r[k] for rows in recipes.values() for r in rows for k in ('file','print_file') if k in r}
    with tempfile.TemporaryDirectory() as tmp:
        rebuilt=Path(tmp)
        for folder in ['src','tools']:
            shutil.copytree(ROOT/folder,rebuilt/folder,ignore=shutil.ignore_patterns('__pycache__'))
        for script in ['build.py','build_variants.py','build_fit_checks.py']:
            subprocess.run([sys.executable,str(rebuilt/'tools'/script)],cwd=rebuilt,check=True)
        # Materialize canonical wide STLs exactly as the packager does; the
        # 256 mm splitter consumes those, the compact BOM and the fit coupons.
        (rebuilt/'models/ams2pro+ht').mkdir(parents=True,exist_ok=True)
        shutil.copy2(wide/'parts.json',rebuilt/'models/ams2pro+ht/parts.json')
        for source,relative in raw.items():
            dest=rebuilt/source.relative_to(ROOT)
            dest.parent.mkdir(parents=True,exist_ok=True)
            trimesh.load_mesh(rebuilt/relative).export(dest)
        subprocess.run([sys.executable,str(rebuilt/'tools/build_small_bed.py')],cwd=rebuilt,check=True)
        for bom in (ROOT/'models/256').glob('*/*/parts.json'):
            assert json.loads(bom.read_text())==json.loads((rebuilt/bom.relative_to(ROOT)).read_text()),bom
        for source in sources:
            if source in raw:
                # The HT packager serializes the mesh loaded from the raw build STL.
                data=trimesh.load_mesh(rebuilt/raw[source]).export(file_type='stl')
            else:
                data=(rebuilt/source.relative_to(ROOT)).read_bytes()
            assert data==source.read_bytes(),('rebuild differs from published STL',source)
    print('PASS:',len(sources),'recipe STLs match regenerated geometry',flush=True)


def validate_profile(manifest,recipes,pose_cache):
    import build_print_profiles as builder
    report=json.loads(manifest.read_text());key=report['printer_key'];target=TARGETS[key]
    assert report['status']=='sliced_not_printed',(manifest,report['status'])
    project=manifest.parent/report['project_file']
    assert hashlib.sha256(project.read_bytes()).hexdigest()==report['project_sha256'],(manifest,'project changed')
    evidence=json.loads((manifest.parent/'slice-validation.json').read_text())
    assert evidence['project_sha256']==report['project_sha256'],(manifest,'stale slice check')
    builder.TARGET=target
    rows={r['id']:r for r in recipes[report['profile']]}
    assert set(rows)=={p['id'] for p in report['parts']},(manifest,'recipe changed')
    for part in report['parts']:
        row=rows[part['id']];source=ROOT/row['file']
        assert part['source']==row['file'] and hashlib.sha256(source.read_bytes()).hexdigest()==part['sha256'],(manifest,part['id'],'source changed')
        cache_key=(key,row['file'],json.dumps(row.get('print_rotation')))
        if cache_key not in pose_cache:
            mesh=trimesh.load_mesh(source)
            if 'print_rotation' in row:
                t=np.eye(4);t[:3,:3]=row['print_rotation'];printed=mesh.copy();printed.apply_transform(t)
                shift=-printed.bounds[0];printed.apply_translation(shift);t[:3,3]=shift
                down=(printed.face_normals[:,2]<-.707)&(printed.triangles_center[:,2]>.25)
                pose={'assembly_to_print':t,'bounds_mm':printed.extents,'supports_required':float(printed.area_faces[down].sum())>1,'brim_mm':3}
            else:_,pose=builder.orient_for_target(mesh,source)
            pose_cache[cache_key]=pose
        pose=pose_cache[cache_key]
        for field in ['assembly_to_print','bounds_mm']:
            assert np.allclose(part[field],pose[field],atol=.0001),(manifest,part['id'],'orientation changed')
        for field in ['supports_required','brim_mm']:
            assert part[field]==pose[field],(manifest,part['id'],'support settings changed')
        normal=np.array(part['assembly_to_print'])[2,:3]
        if report['profile'].startswith('common/pegboard-'):
            assert np.allclose(normal,[0,0,1]) and part['bed_contact_area_mm2']>5500,(manifest,part['id'],'pegboard base')
        if report['profile'].endswith('slot-plate-layer') and part['id'].rstrip('ab') in ('NA03','NA04','NB03','NB04','A01','A02','B03','B04'):
            assert part['id'].endswith(('a','b')),(manifest,part['id'],'unsplit carrier')
            sign=1 if part['id'].endswith('a') else -1
            assert np.allclose(normal,[0,sign,0]) and part['bed_contact_area_mm2']>290,(manifest,part['id'],'carrier end')
        if target['group']=='h-series' and report['profile'].endswith('drawer-layer'):
            if source.stem.endswith(('drawer_1','drawer_2','drawer_3')):
                footprint=np.prod(part['bounds_mm'][:2])
                assert np.allclose(normal,[0,0,1]) and part['bed_contact_area_mm2']>.98*footprint,(manifest,part['id'],'suspended floor')
            if 'divider_' in source.stem:
                assert np.allclose(normal,[0,0,1]) and part['bed_contact_area_mm2']>2000,(manifest,part['id'],'divider rests on tabs')
        if target['group']=='h-series' and ('end_left' in source.stem or 'end_right' in source.stem):
            assert np.allclose(np.array(part['assembly_to_print'])[2,:3],[0,0,1]),(manifest,part['id'],'seat must face up')
            assert part['bed_contact_area_mm2']>8500,(manifest,part['id'],'insufficient flat base')
    folder=ROOT/'output/print-profiles'/key/report['profile']
    groups=[g['objects'] for g in json.loads((folder/'assembly.json').read_text())['plates']]
    paths=[str(folder/(p['id']+'-'+Path(p['source']).stem+'.stl')) for p in report['parts']]
    if target['group']=='256' and report['profile']=='ams2pro-ht/02-eight-slot-plate-layer':
        assert len(groups)<=2,(manifest,'a carrier was left on a separate plate')
    if target['group']=='h-series':
        if report['profile']=='ams2pro-ht/01-five-slot-plate-layer':
            assert len(groups)==1,(manifest,'five-slot layer split')
        if report['profile']=='ams2pro/2-drawer-layer':
            assert len(groups)==2,(manifest,'compact drawer grouping')
        if report['profile']=='ams2pro/device-top' and key in ('h2s','h3c'):
            assert len(groups)==1,(manifest,'top frames split')
    options=builder.packing_options(key,report['profile'])
    validate(groups,paths,target,top=options['top'],local_clearance=options['local_clearance'])
    expected=pack(paths,report['parts'],target,**options)
    assert len(expected)==len(groups),(manifest,'layout no longer matches packing rules')
    for actual,wanted in zip(groups,expected):
        assert [o['path'] for o in actual]==[o['path'] for o in wanted],(manifest,'different grouping')
        for a,b in zip(actual,wanted):
            for axis in ['pos_x','pos_y']:
                assert np.allclose(a.get(axis,[0]),b.get(axis,[0]),atol=.0001),(manifest,'different placement')
    # Preserve the original generation hashes; separately record that the output
    # still matches current rules when a code change has no effect on this profile.
    proof={'project_sha256':report['project_sha256'],
        'rule_source_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [ROOT/'tools/print_layout.py',ROOT/'tools/build_print_profiles.py',ROOT/'tools/print_profile_targets.py',Path(__file__).resolve()]},
        'checks':['source geometry','orientation transforms','support flags','brim clearance','plate groups','XY placement']}
    validation=ROOT/report['validation_source']['file']
    findings=json.loads(validation.read_text())
    if report['validation_source']['file']=='models/ams2pro+ht/validation.json':
        assert findings['printing_failures']==[] and findings['printing_statuses']==['ok'],validation
    else:
        assert all(p['status']=='ok' for p in findings['parts']),validation
    proof.update(model_sources_sha256=builder.model_source_digest(),validation_sha256=builder.digest(validation))
    (manifest.parent/'layout-rule-validation.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--all',action='store_true');args=parser.parse_args()
    if args.all:
        from build_print_profiles import recipes
        large=dict(recipes('h2s'));small=dict(recipes('x2d'));pose_cache={}
        verify_recipe_sources({**{'large/'+k:v for k,v in large.items()},**small})
        for key in TARGETS:
            for manifest in sorted((ROOT/'print-profiles'/key).glob('*/*/manifest.json')):
                validate_profile(manifest,small if TARGETS[key]['group']=='256' else large,pose_cache)
                print('PASS layout:',key,str(manifest.parent.relative_to(ROOT/'print-profiles'/key)),flush=True)
    folder=ROOT/'output/print-profiles/x2d/ams2pro/1-drawer-layer'
    groups=[g['objects'] for g in json.loads((folder/'assembly.json').read_text())['plates']]
    paths=[obj['path'] for group in groups for obj in group]
    validate(groups,paths,TARGETS['x2d'],top=True)
    assert any('NC05J-' in path for path in paths) and any('NC07J-' in path for path in paths),'compact beams missing'
    assert len(groups)<=3,'AMS-only single drawer layout regressed'
    for group in groups:
        names=[Path(obj['path']).stem for obj in group]
        if any('drawer_half_' in name for name in names):
            assert sum(name.startswith(('NC05J-','NC07J-')) for name in names)==1,('missing flat beam',names)
    drawer_layer=ROOT/'models/ams2pro/1-drawer-layer'
    for name in ['front_beam_1','front_beam_2']:
        m=trimesh.load_mesh(drawer_layer/(name+'.stl'))
        _,pose=orient_for_area(m,TARGETS['x2d']['area'],260)
        assert pose['bounds_mm'][2]<=6.001 and pose['bed_contact_area_mm2']>3000,pose
    for name in ['drawer_half_1','drawer_half_2']:
        m=trimesh.load_mesh(drawer_layer/(name+'.stl'))
        for key in ['x2d','h2s']:
            _,pose=orient_for_area(m,TARGETS[key]['area'],TARGETS[key]['height'])
            assert pose['downward_area_mm2']<10 and pose['bed_contact_area_mm2']>12000,pose
    for source,height in [('models/common/end_left_60_plain.stl',63),
                          ('models/ams2pro/2-drawer-layer/drawer_1.stl',53),
                          ('models/ams2pro/8-slot-plate-layer/plate_carrier_left.stl',60)]:
        m=trimesh.load_mesh(ROOT/source)
        _,pose=orient_for_area(m,TARGETS['h2s']['area'],340)
        assert pose['bounds_mm'][2]<=height+.001,('unnecessary tall pose',source,pose)
    for name in ['E01-3drawers_divider_1.stl','E02-3drawers_divider_2.stl']:
        m=trimesh.load_mesh(ROOT/'models/ams2pro+ht/05-triple-drawer-layer/parts'/name)
        _,pose=orient_for_area(m,TARGETS['h2s']['area'],340,rotation=([1,0,0],0))
        assert pose['bounds_mm'][2]<=58.001 and pose['bed_contact_area_mm2']>2000,pose
    # Two flat drawer bodies fit side by side on the larger bed. Starting in the
    # center used to waste both remaining strips of space and force two plates.
    with tempfile.TemporaryDirectory() as temporary:
        m=trimesh.load_mesh(ROOT/'models/ams2pro/2-drawer-layer/drawer_1.stl')
        m,pose=orient_for_area(m,TARGETS['h2s']['area'],340)
        m.apply_translation([170-m.extents[0]/2,160-m.extents[1]/2,0])
        path=str(Path(temporary)/'drawer.stl');m.export(path)
        packed=pack([path,path],[pose,pose],TARGETS['h2s'])
        assert len(packed)==1,'two large-bed drawer bodies should share a plate'
        validate(packed,[path,path],TARGETS['h2s'])
    # Ensure the checker rejects the failure it is intended to catch.
    bad=[[dict(groups[0][0]),dict(groups[0][0])]]
    try:validate(bad,[bad[0][0]['path']]*2,TARGETS['x2d'])
    except AssertionError:pass
    else:raise AssertionError('overlap check did not reject duplicate placement')
    print('PASS footprints, brims, rail grouping, front and rear drawer-half orientations and overlap rejection')
