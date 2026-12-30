"""Publish checks and a deterministic work list for the wardrobe. No network access."""
from pathlib import Path
import hashlib, json, os, struct, subprocess, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'src'))
from catalogue import PLATES,PLATE
from validate_rig import clip_kind

PHASES=('anatomy','geometry','rig','animation','cloth','engine')
STATUS=HERE/'status.json'
ORDER=sorted(PLATE,key=lambda c:(0,int(c[2]),int(c[0]),int(c[1])) if c.isdigit() else
             (1 if c[0]=='S' else 2,int(c[2:]),int(c[1]),0))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def run(cmd):
    r=subprocess.run(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    if r.returncode:
        print(r.stdout)
        raise SystemExit(r.returncode)
    lines=[x for x in r.stdout.splitlines() if x.startswith('PASS ')]
    print(*lines,sep='\n')
    return {x.split()[1]:x for x in lines}


def validate(ids,records):
    if not ids or len(ids)!=len(set(ids)) or not set(ids)<=set(records):
        raise SystemExit('Specify unique IDs present in catalog.json')
    for code in ids:
        r=records[code]
        if any(r[k]!=PLATE[code][k] for k in ('title','people','faction','region')):
            raise ValueError('Identity mismatch for '+code)
        for k in ('source','blender','glb','views'):
            if not (ROOT/r[k]).is_file():raise FileNotFoundError(r[k])
        data=(ROOT/r['views']).read_bytes()
        if data[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',data[16:24])!=(2120,840):
            raise ValueError('Expected a rendered four-view PNG for '+code)
    # Bound memory and keep Blender's buffered file-read diagnostics from
    # splitting a PASS line on long runs. Require both tools for every ID.
    a,b={},{}
    for start in range(0,len(ids),24):
        batch=ids[start:start+24]
        for engine,output,cmd in (
            ('Blender',a,[os.getenv('BLENDER','blender'),'-b','--factory-startup','--disable-autoexec',
                 '--python-exit-code','1','-P',str(ROOT/'src/verify.py'),'--']),
            ('Godot',b,[os.getenv('GODOT','godot'),'--headless','--script',
                 str(ROOT/'check.gd'),'--',str(ROOT)])):
            rows=run([*cmd,*batch])
            if set(rows)!=set(batch):
                raise ValueError(f'{engine} result mismatch: {sorted(set(rows)^set(batch))}')
            output.update(rows)
    for report_stem, script, prefix, label, expected_ids in [
            ('wing','check_wings','WING ','Wing membrane and GLB alpha',{'311','321','331','341'}),
            ('birdfolk','check_birdfolk','BIRD ','Birdfolk rest-pose',{'611','621','631','641'}),
            ('guardian','check_guardians','GROVE ','Forest guardian clearance',{'911','921','931','941'}),
            ('travellers','check_travellers','TRAVEL ','Travellers garment and hardware',{'112','122','132','212'}),
            ('harbour','check_harbour','QUAY ','Harbour fittings and rigid wing spread',{'222','232','242','312'}),
            ('pilot','check_wings','WING ','Pilot membranes and GLB alpha',{'312'}),
            ('nave','check_nave','NAVE ','Dry Nave masks and hoods',{'413','423','433','443'}),
            ('rook','check_rook','ROOK ','Rookery children fit',{'613','623','633','643'}),
            ('crag','check_crag','CRAG ','Young Hornfolk fit',{'513','523','533','543'}),
            ('orchard','check_orchard','ORCHARD ','Orchard attachments and rigid wing arcs',{'313','323','333','343'}),
            ('young-wings','check_wings','WING ','Young wing surfaces',{'313','323','333','343'}),
            ('flight','check_flight','FLIGHT ','Adult wing excursion',{'V103','V203','V403','V119','V219','V319','V419'}),
            ('flight-film','check_wings','WING ','Adult membrane separation',{'V103','V203','V403','V119','V219','V319','V419'}),
            ('loft','check_loft','LOFT ','Orchard menswear',{'V111','V211','V311','V411'}),
            ('loft-film','check_wings','WING ','Orchard membrane separation',{'V111','V211','V311','V411'}),
            ('court','check_court','COURT ','Dry Nave tailoring',{'V104','V204','V404','V112','V212','V312','V412','V121','V221','V321','V421'}),
            ('airmen','check_wings','WING ','Three membrane sets and GLB alpha',{'322','332','342'}),
            ('ropewalk','check_ropewalk','WALK ','Fittings, wing spread and mask tilt',{'322','332','342','412'}),
            ('snow','check_snow','SNOW ','Masks, lacing, rigid reach and horn turns',{'422','432','442','512'}),
            ('port','check_quay_children','PORT ','Harbour children fit',{'213','223','233','243'}),
            ('shaft','check_shaft','SHAFT ','Hem, plait, elbow arcs and side buckles',{'522','532','542','612'}),
            ('cliff','check_cliff','CLIFF ','Rider, founder and singer fit',{'622','632','642'}),
            ('bearfolk','check_bearfolk','BEAR ','Bearfolk garment and rigid bell',{'811','821','831','841'}),
            ('bear-cubs','check_bear_cubs','CUB ','Bearfolk child fit',{'813','823','833','843'}),
            ('fox-womenswear','check_fox_womenswear','DEN ','Foxfolk womenswear',{'S107','V107','V307','V407'}),
            ('bear-variations','check_bear_variations','CONTACT ','Bearfolk menswear',{'V116','V216','V316','V416'}),
            ('bear-dress','check_bear_dress','DRESS ','Bearfolk ceremonial dress',{'S108','V208','V308','V408'}),
            ('horn-women','check_horn_women','RAM ','Hornfolk women variations',{'V125','V225','V325','V425'}),
            ('elf-town','check_elf_town','TOWN ','Elven town clothes',{'V124','V224','V324','V424'}),
            ('elf-women','check_elf_women','ELF ','Elven women variations',{'V101','V201','V301','V401'}),
            ('horn-men','check_horn_men','HORN ','Hornfolk men variations',{'V113','V213','V313','V413'}),
            ('knyt-men','check_knyt_men','KNYT ','Knytling men variations',{'V210','V310','V410'}),
            ('knyt-women','check_knyt_women','KNW ','Knytling women variations',{'V102','V202','V302','V402'}),
            ('knyt-trade','check_knyt_trade','KTR ','Knytling trades',{'V123','V223','V323','V423'}),
            ('horn-garden','check_horn_garden','GRDN ','Hornfolk garden workers',{'V117','V217','V317','V417'}),
            ('bird-women','check_bird_women','AVIA ','Birdfolk women',{'V106','V206','V306','V406'}),
            ('elf-men','check_elf_men','ECAB ','Elven men variations',{'V109','V209','V309','V409'}),
            ('horn-snow','check_horn_snow','SNOW ','Hornfolk layered garments',{'V120','V220','V320','V420'}),
            ('bird-men','check_bird_men','AVIM ','Birdfolk men',{'V114','V314','V414'}),
            ('elf-river','check_elf_river','RIV ','Elven women by the river',{'V118','V218','V318','V418'}),
            ('bird-alarm','check_bird_alarm','ALRM ','Birdfolk alarm flight',{'S106'}),
            ('elf-summer','check_elf_summer','SEAS ','Elven seasonal studies',{'S101','S301','S401'}),
            ('horn-seeds','check_horn_seeds','SPROUT ','Hornfolk seed keepers',{'V122','V222','V322','V422'}),
            ('knyt-interim','check_knyt_interim','COIL ','Knytling interim studies',{'S102','S202','S402'}),
            ('shadow-interim','check_shadow_interim','MASK ','Shadowfolk interim studies',{'S304','S404'}),
            ('horn-shift','check_horn_shift','SHIFT ','Hornfolk shift workers',{'V105','V205','V305'}),
            ('wing-interim','check_wing_interim','ORCHID ','Wingfolk interim studies',{'S103','S303'}),
            ('bear-men','check_bear_men','BRUIN ','Bearfolk men rest fit',{'812','822','832','842'}),
            ('fox-variations','check_fox_variations','DEN ','Foxfolk tailoring',{'V115','V215','V315','V415'}),
            ('fox-men','check_fox_men','DEN ','Foxfolk men fit and topology',{'712','722','732','742'}),
            ('foxfolk','check_foxfolk','FOX ','Foxfolk garment and rigid ear',{'711','721','731','741'})]:
        reports={item['id']:item for item in read(HERE/(report_stem+'-checks.json'))}
        if set(reports)!=expected_ids:
            raise ValueError('Missing measurements for '+label)
        check_ids=[code for code in ids if code in reports]
        if check_ids:
            checked=subprocess.run([os.getenv('BLENDER','blender'),'-b','--factory-startup','--disable-autoexec',
                 '--python-exit-code','1','-P',str(ROOT/'src'/(script+'.py')),'--',*check_ids],
                 cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            measured=[json.loads(line[len(prefix):]) for line in checked.stdout.splitlines() if line.startswith(prefix)]
            if checked.returncode or measured!=[reports[code] for code in check_ids]:
                print(checked.stdout)
                raise ValueError(label+' measurements changed')
            print(label+' checks passed for',*check_ids)
    # Check the generated Godot materials as well as the GLB declarations.
    membranes={item['id']:item for name in ('wing','pilot','airmen','young-wings','flight-film','loft-film')
               for item in read(HERE/(name+'-checks.json'))}
    runtime={item['id']:item for item in read(HERE/'godot-membranes.json')+read(HERE/'airmen-godot.json')+read(HERE/'young-wings-godot.json')+read(HERE/'flight-godot.json')+read(HERE/'loft-godot.json')}
    if set(runtime)!=set(membranes):
        raise ValueError('Godot membrane records incomplete')
    wing_ids=[code for code in ids if code in runtime]
    if wing_ids:
        checked=subprocess.run([os.getenv('GODOT','godot'),'--headless','--script',
            str(ROOT/'src/check_membranes.gd'),'--',str(ROOT),*wing_ids],cwd=ROOT,
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        measured=[json.loads(line[len('MEMBRANES '):]) for line in checked.stdout.splitlines()
                  if line.startswith('MEMBRANES ')]
        if checked.returncode or measured!=[runtime[code] for code in wing_ids]:
            print(checked.stdout)
            raise ValueError('Godot wing material settings changed')
        for code in wing_ids:
            expected={m['name']:sorted(m['alpha']) for m in membranes[code]['membranes']}
            actual={name:sorted(m['alpha']) for name,m in runtime[code]['wings'].items()}
            if actual!=expected:
                raise ValueError('Godot alpha values differ from GLB on '+code)
        print('Godot membrane checks passed for',*wing_ids)
    court_ids=[code for code in ids if code in {'V104','V204','V404','V112','V212','V312','V412','V121','V221','V321','V421'}]
    if court_ids:
        saved={r['id']:r for r in read(HERE/'court-godot.json')}
        fits={r['id']:r for r in read(HERE/'court-checks.json')}
        checked=subprocess.run([os.getenv('GODOT','godot'),'--headless','--script',
            str(ROOT/'src/check_court.gd'),'--',str(ROOT),*court_ids],cwd=ROOT,
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        measured=[json.loads(line[5:]) for line in checked.stdout.splitlines() if line.startswith('MASK ')]
        if checked.returncode or measured!=[saved[code] for code in court_ids]:
            print(checked.stdout)
            raise ValueError('Dry Nave import changed')
        for code in court_ids:
            fit_record,godot_record=fits[code],saved[code]
            if fit_record['alpha_milli']!=godot_record['alpha_milli']:
                raise ValueError('Shell transmission changed on '+code)
            if len(fit_record['probes'])!=len(godot_record['bounds_mm']):
                raise ValueError('Different Dry Nave probe counts on '+code)
            for test,actual in zip(fit_record['probes'],godot_record['bounds_mm']):
                boxes=test['bounds_mm']
                if len(boxes)!=7 or len(actual)!=7 or any(
                        len(x)!=6 or len(y)!=6 or max(abs(i-j) for i,j in zip(x,y))>1
                        for x,y in zip(boxes,actual)):
                    raise ValueError('Dry Nave bounds differ by more than 1 mm on '+code)
        print('Godot Dry Nave checks passed for',*court_ids)
    rook_ids=[code for code in ids if code in {'613','623','633','643'}]
    if rook_ids:
        saved={r['id']:r for r in read(HERE/'rook-godot.json')}
        fits={r['id']:r for r in read(HERE/'rook-checks.json')}
        checked=subprocess.run([os.getenv('GODOT','godot'),'--headless','--script',
            str(ROOT/'src/check_rook.gd'),'--',str(ROOT),*rook_ids],cwd=ROOT,
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        measured=[json.loads(line[5:]) for line in checked.stdout.splitlines() if line.startswith('FANS ')]
        if checked.returncode or measured!=[saved[code] for code in rook_ids]:
            print(checked.stdout)
            raise ValueError('Imported feather sweep changed')
        for code in rook_ids:
            aabb=fits[code]['bounds_mm']
            imported=saved[code]['bounds_mm']
            if len(aabb)!=26 or len(imported)!=26 or any(
                    len(x)!=6 or len(y)!=6 or max(abs(i-j) for i,j in zip(x,y))>1
                    for x,y in zip(aabb,imported)):
                raise ValueError('Feather bounds differ by more than 1 mm on '+code)
        print('Godot feather sweeps passed for',*rook_ids)
    hood_ids=[code for code in ids if code in {'413','423','433','443'}]
    if hood_ids:
        saved={r['id']:r for r in read(HERE/'nave-godot.json')}
        fits={r['id']:r for r in read(HERE/'nave-checks.json')}
        checked=subprocess.run([os.getenv('GODOT','godot'),'--headless','--script',
            str(ROOT/'src/check_hood.gd'),'--',str(ROOT),*hood_ids],cwd=ROOT,
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        measured=[json.loads(line[5:]) for line in checked.stdout.splitlines() if line.startswith('FOLD ')]
        if checked.returncode or measured!=[saved[code] for code in hood_ids]:
            print(checked.stdout)
            raise ValueError('Imported hood keys changed')
        for code in hood_ids:
            poses=fits[code]['samples']
            offsets=saved[code]['top_offsets_mm']
            if len(poses)!=21 or len(offsets)!=21 or any(
                    abs(1000*(poses[0]['top_m']-p['top_m'])-d)>1 for p,d in zip(poses,offsets)):
                raise ValueError('Hood travel differs by more than 1 mm on '+code)
        print('Godot hood travel passed for',*hood_ids)
    return {code:{'blender':a[code],'godot':b[code],
                  'sha256':{k:digest(ROOT/records[code][k]) for k in ('source','blender','glb','views')}} for code in ids}


def main():
    args=sys.argv[1:]
    command=args[0] if args else 'next'
    old=read(STATUS) if STATUS.exists() else {}
    records=read(ROOT/'catalog.json')
    rec={r['code']:r for r in records}
    if not set(rec)<=set(PLATE) or len(rec)!=len(records):raise ValueError('Catalogue ID mismatch')
    bases=old.get('verified_bases',{})
    finish=old.get('finishing',{})
    if command=='verify':
        ids=args[1:] or list(rec)
        bases.update(validate(ids,rec))
    elif command=='audit':
        if set(bases)!=set(rec):raise SystemExit('Unexpected or unverified records')
        current=validate(list(rec),rec)
        for k in rec:
            if current[k]['sha256']!=bases[k]['sha256']:raise SystemExit('Asset changed since review '+k)
        print('All registered base assets match their recorded checksums.')
    elif command=='refresh':
        if set(bases)!=set(rec):
            raise SystemExit('Verify the new bases before refreshing the rig register')
    elif command!='next':
        raise SystemExit('Use next, verify [IDs], refresh or audit')
    if not set(bases)<=set(rec) or not set(finish)<=set(bases):
        raise SystemExit('Status references an unregistered ID')
    if len({v['sha256']['glb'] for v in bases.values()})!=len(bases):
        raise SystemExit('Two IDs contain the same GLB')
    rigs=set()
    hashes={}
    verbs={}
    triangles={}
    for path in sorted((HERE/'rigs').glob('*.json')):
        code=path.stem
        record=read(path)
        outcome=record['validator']
        if code not in bases or outcome['plate']!=code or outcome['errors'] or not record['godot'].startswith(code+'.glb  '):
            raise ValueError('Invalid rig evidence for '+code)
        actions=[n for n in outcome['clips'] if clip_kind(n,code)=='action']
        verbs[code]=', '.join(a.split('_',2)[-1].replace('_',' ') for a in actions)
        files=record['sha256']
        if 'rigged/'+code+'.glb' not in files or not any(k.endswith('.png') for k in files):
            raise ValueError('Missing rig or sheet for '+code)
        for name,value in files.items():
            f=(ROOT/name).resolve()
            if ROOT not in f.parents or (command=='audit' or f.exists()) and digest(f)!=value:
                raise ValueError('Changed export or pose evidence for '+code)
        hashes[code]=files['rigged/'+code+'.glb']
        rigs.add(code)
    if command=='audit':
        if rigs!={p.stem for p in (ROOT/'rigged').glob('*.glb')}:
            raise ValueError('Rig exports and test records differ')
        if rigs:
            subprocess.run([sys.executable,str(ROOT/'src/validate_rig.py'),str(ROOT/'rigged')],check=True)
            subprocess.run([os.getenv('GODOT','godot'),'--headless','--script',str(ROOT/'rig_smoke.gd'),
                            '--',str(ROOT/'rigged')],check=True)
    if any('engine' in stages and code not in rigs for code,stages in finish.items()):
        raise ValueError('Final approval requires a tested export and pose evidence')
    for code,stages in finish.items():
        if set(stages)!=set(PHASES[:len(stages)]):raise ValueError('Unexpected finishing stages '+code)
        for stage,file in stages.items():
            path=(HERE/file).resolve()
            if HERE not in path.parents or not path.is_file() or path.suffix!='.json':
                raise ValueError('Missing finishing report for '+code)
            report=read(path)
            if code in rigs and report.get('asset_sha256')!=hashes[code]:
                raise ValueError('Recheck stage after changing the rig for '+code)
            if report.get('id')!=code or report.get('stage')!=stage or report.get('passed') is not True or not report.get('evidence'):
                raise ValueError('Invalid finishing report for '+code)
            if stage=='geometry':
                triangles[code]=report['evidence']['triangles']
    pending=[code for code in ORDER if code not in bases]
    queue=pending if pending else [c for c in ORDER if len(finish.get(c,{}))<len(PHASES)]
    phase='base' if pending else ('finishing' if queue else 'final audit')
    totals={k:sum(k in stages for stages in finish.values()) for k in PHASES}
    states={c:('verified' if 'engine' in finish.get(c,{}) else 'rigged' if c in rigs else
               'base done' if c in bases else 'missing') for c in ORDER}
    summary=dict(plate_count=len(PLATE),verified_base_count=len(bases),phase=phase,
                 verified_finishing_counts=totals,next_batch=queue[:4],pending_base_ids=pending,
                 plate_status=states,rigged_count=len(rigs),verified_bases=bases,finishing=finish)
    if command=='audit' and summary!=old:
        raise ValueError('Register is stale. Review the evidence and refresh the register.')
    print(phase, len(bases),'of',len(PLATE),'bases verified.',*(queue[:4] or ['No plates pending.']))
    if command not in ('verify','refresh'):return
    lines=['# Production register','',
           f'**{len(bases)} of {len(PLATE)}** base models verified · **{len(rigs)}** rigged · **{totals["engine"]}** passed all motion and engine checks',
           '', '[Procedure](README.md) · '
               '[Quality gate](QUALITY-GATE.md) · [Collection audit](collection-audit.md) · '
               '[Physics and materials](../MECHANICS.md) · '
               '[Couriers, weavers and hosts in motion](fox-womenswear-motion.md) · '
               '[The Basket Dancer turns](basket-dancer.md) · '
               '[The Candle Maker replaces a hem](candle-maker.md) · '
               '[The Copper Heiress on the stair](copper-heiress.md) · '
               '[Hornfolk women at work and at the feast](forge-women-motion.md) · '
               '[Hornfolk women in motion](horn-women-motion.md) · '
               '[Hornfolk women variations](horn-women.md) · '
               '[Elven town clothes in motion](elf-town-motion.md) · '
               '[Willowmere men in motion](willow-men-motion.md) · '
               '[Willowmere trail and court motions](willow-women-motion.md) · '
               '[Elven town clothes](elf-town.md) · '
               '[Willowmere women in motion](elf-women-motion.md) · '
               '[Elven women variations](elf-women.md) · '
               '[Hornfolk men at work](forge-men-motion.md) · '
               '[Hornfolk men in motion](horn-men-motion.md) · '
               '[Hornfolk men variations](horn-men.md) · '
               '[Bellman, button caster and customs clerk in motion](knyt-men-motion.md) · '
               '[Knytling men variations](knyt-men.md) · '
               '[Knytling women in motion](knyt-women-motion.md) · '
               '[Knytling women variations](knyt-women.md) · '
               '[Pipe, procession, ice and pivot](knyt-trade-motion.md) · '
               '[Knytling trades](knyt-trade.md) · '
               '[Forest guardians in motion](horn-garden-motion.md) · '
               '[Hornfolk garden workers](horn-garden.md) · '
               '[Birdfolk women in motion](bird-women-motion.md) · '
               '[Birdfolk women](bird-women.md) · '
               '[Elven performers in motion](elf-men-motion.md) · '
               '[Elven men variations](elf-men.md) · '
               '[Snow and evening dress in motion](horn-snow-motion.md) · '
               '[Hornfolk layered garments](horn-snow.md) · '
               '[Birdfolk men in motion](bird-men-motion.md) · '
               '[Birdfolk men](bird-men.md) · '
               '[Elven river studies in motion](elf-river-motion.md) · '
               '[Elven women by the river](elf-river.md) · '
               '[Braking over Haldren](bird-alarm-motion.md) · '
               '[Birdfolk alarm flight](bird-alarm.md) · '
               '[Summer fittings in motion](elf-summer-motion.md) · '
               '[Elven seasonal studies](elf-summer.md) · '
               '[Seed keepers in motion](horn-seeds-motion.md) · '
               '[Hornfolk seed keepers](horn-seeds.md) · '
               '[Coils below the pack, ribbons and pearls](knyt-interim-motion.md) · '
               '[Knytling interim studies](knyt-interim.md) · '
               '[Listening guard and approaching judge](shadow-interim-motion.md) · '
               '[Shadowfolk interim studies](shadow-interim.md) · '
               '[Springs, throw rope and sample pockets](horn-shift-motion.md) · '
               '[Hornfolk shift workers](horn-shift.md) · '
               '[Flight variations](flight-variation-motion.md) · [Tentmaker](V221-motion.md) · '
               '[Signal operator](V121-motion.md) · [Dry Nave variants](nave-variants-motion.md) · '
               '[Bellows tread](v312-motion.md) · '
               '[Memorial guest](V412-motion.md) · '
               '[Flight harness and pear reach](wing-interim-motion.md) · '
               '[Folding collar, velvet stride and three steps](shadow-lantern-motion.md) · '
               '[Free fall, fan, soloist and pivot](wing-evening-motion.md) · '
               '[Survey, sprint, hop bag and one wingbeat](wing-men-motion.md) · '
               '[Wingfolk interim studies](wing-interim.md) · '
               '[Foxfolk women variations](fox-womenswear.md) · '
               '[Bearfolk men variations in motion](bear-variations-motion.md) · '
               '[Bearfolk men variations](bear-variations.md) · '
               '[Bearfolk women in motion](bear-dress-motion.md) · '
               '[Bearfolk women variations](bear-dress.md) · '
               '[Foxfolk women in motion](fox-women-motion.md) · '
               '[Foxfolk men](fox-men.md) · '
               '[Foxfolk variations](fox-variations.md) · '
               '[Bearfolk children in motion](bear-cub-motion.md) · '
               '[Bearfolk children](bear-cubs.md) · '
               '[Bearfolk women in motion](bear-women-motion.md) · '
               '[Bearfolk men](bear-men.md) · '
               '[Dust Rider](V207-motion.md) · '
               '[The glassblower at rest](V321-motion.md) · '
               '[Five merchant seals](V421-motion.md) · '
               '[Cold store worker](V108-motion.md) · '
               '[Bearfolk motions](bear-motion.md) · '
               '[Elven children](elf-children.md) · '
               '[Fox cubs in motion](cub-motion.md) · '
               '[Fox cubs](fox-cubs.md) · '
               '[Mittens, saddle fold, clasps and spring hop](glade-young-motion.md) · '
               '[Pouch reach, brim, press pedal and dock launch](glade-men-motion.md) · '
               '[Four wings in motion](glade-motion.md) · '
               '[Wingfolk](wingfolk.md) · [Orchard children](orchard-children.md) · [Three wing fittings](flight-studies.md) · [Dawn wings](dawn-wings.md) · [Orchard men](loft-men.md) · [Dry Nave masks](nave-court.md) · [Dry Nave men](nave-men.md) · [Final four masks](last-masks.md) · [Dry Nave children](nave-children.md) · [Rookery children](rook-children.md) · [Young Hornfolk](crag-children.md) · '
               '[Lift mechanic in motion](V110-motion.md) · '
               '[The line rail, saddle grip, squat and ferry signal](harbour-women-motion.md) · '
               '[Canal workers in motion](canal-men-motion.md) · '
               '[Harbour children in motion](quay-motion.md) · '
               '[Harbour children](harbour-children.md) · '
               '[Rider, founder and singer](rider-founder-singer.md) · '
               '[From the stable to the shaft](stable-to-shaft.md) · '
               '[Winter and water](winter-and-water.md) · '
               '[From the well to the ropewalk](well-to-ropewalk.md) · '
               '[Harbour and sky](harbour-and-sky.md) · '
               '[From Hushfell to Leth](hushfell-to-leth.md) · '
               '[Antlers, plaits and seed pockets in motion](forest-motion.md) · '
               '[Forest guardians](forest-guardians.md) · '
               '[Bearfolk](bearfolk.md) · '
               '[Adult Foxfolk](foxfolk.md) · '
               '[The Wind Reader in motion](wind-reader.md) · '
               '[Birdfolk women of the first collection in motion](bird-first-motion.md) · '
               '[Shaft guard, migrant, founder and singer](bird-original-men-motion.md) · '
               '[Rookery Stair children in motion](rook-motion.md) · '
               '[Birdfolk](birdfolk.md) · '
               '[Fastenings, paddock rail, bread and cape](forge-children-motion.md) · '
               '[Hornfolk](hornfolk.md) · '
               '[Bench, saddle step, lunge and bells](nave-women-motion.md) · '
               '[Rope, winter saddle, copper sheet and catch](nave-men-motion.md) · '
               '[Sledge, horn button, step and rail](nave-children-motion.md) · '
               '[Shadowfolk](shadowfolk.md) · '
               '[Measurements and checksums](status.json) · '
               '[Finishing](HANDOFF.md)','',
           '| Faction | Verified bases | Total plates | Finished |','| --- | ---: | ---: | ---: |']
    for f in ('Skeld Watch','Stormkin','Hearthbound','Merefolk'):
        keys=[p['id'] for p in PLATES if p['faction']==f]
        lines.append(f'| {f} | {sum(k in bases for k in keys)} | {len(keys)} | {sum("engine" in finish.get(k,{}) for k in keys)} |')
    lines+=['','## Next group','', ' · '.join(f'[{c} · {PLATE[c]["title"]}](../../veyr-wardrobe/{PLATE[c]["page"]})' for c in queue[:4]) or 'Final audit',
            '', '## Verified models','',
            '| Design | People | Faction | Static study | Study triangles | Rig triangles | Plate action | Status and evidence |','| --- | --- | --- | --- | ---: | ---: | --- | --- |']
    for c in reversed(bases):
        r=rec[c]
        stage=states[c]
        budget=f'{triangles[c]:,}' if c in triangles else '—'
        verb=verbs.get(c,'—')
        if c in rigs:
            poses='../rigged/evidence/V108/V108-poses.png' if c=='V108' else f'poses/{c}.png'
            stage+=f' · [Animation](../rigged/{c}.glb) · [Poses]({poses}) · [Checks](rigs/{c}.json)'
        lines.append(f'| [{c} · {r["title"]}](../{r["reference"]}) | {r["people"]} | {r["faction"]} | [Blender](../{r["blender"]}) · [GLB](../{r["glb"]}) · [Views](../{r["views"]}) | {r["triangles"]:,} | {budget} | {verb} | {stage} |')
    lines+=['','## Missing bases','']
    if not pending:lines.append('None.')
    lines+=[f'- [{c} · {PLATE[c]["title"]}](../../veyr-wardrobe/{PLATE[c]["page"]})' for c in pending]
    (HERE/'index.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    STATUS.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
