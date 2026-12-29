"""Append-only headless playtest. Address a checkpoint by folder/number."""
from debug import *
import importlib.util
from types import SimpleNamespace
from PIL import ImageDraw
import sys,os
from build import sha
GALLERY=Path(os.environ.get('FAMISTA_GALLERY',Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))/'skills/playtest-retro-trans-game/scripts/gallery.py'))
def archive(root,batch,stage,names):
    if not GALLERY.is_file():raise FileNotFoundError('Set FAMISTA_GALLERY to the optional playtest gallery.py file')
    spec=importlib.util.spec_from_file_location('gallery',GALLERY)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    run=root/batch
    records=json.loads((run/'log.json').read_text())
    manifest=root/'screenshots.json'
    rows=json.loads(manifest.read_text()) if manifest.exists() else []
    start=len(rows)+1
    for entry in names.split('|'):
        token,title=entry.split(' ',1)
        i,*flags=token.split(',')
        r=records[int(i)]
        note=title.split('~',1)
        args=SimpleNamespace(run=root,image=run/r['file'],build=r['build'],stage=stage,screen=note[0],
            route=batch+'/'+i+' from '+r['start']+' via '+r['input'],note=note[-1] if len(note)>1 else '',
            bug=flags[0] if flags else '',result=flags[1] if flags else '')
        mod.archive(args,rows)
    mod.check(root,rows,True);mod.render(root,rows)
    print(start,len(rows))
def seq(root,last):
    parts=[]
    while last not in ('fresh','credits') and not last.startswith('save='):
        label,n=last.split('/')
        log=json.loads((root/label/'log.json').read_text())[:int(n)+1]
        parts.insert(0,[e['input'] for e in log])
        last=log[0]['start']
    return last,sum(parts,[])

def advance(g,step):
    repeat,sep,key=step.partition('*')
    if not sep:key=step
    for _ in range(int(repeat) if sep else 1):
        if '/' in key:
            k,press,release=key.split('/')
            g.run(int(press),k);g.run(int(release))
        else:steps(g,key)

def test(root,batch,start,commands):
    out=root/batch
    inputs=commands.split();print(batch,start,len(inputs),inputs[:3])
    if '--run' not in sys.argv:return
    digest=sha(ROM.read_bytes())
    assert digest==json.loads(LAYOUT.read_text())['output_sha256']
    build=VERSION+'+'+digest[:10]+'-h'+sha(Path(__file__).read_bytes())[:6]
    out.mkdir(parents=True)
    g=new();log=[];backing=b''
    try:
        if start=='credits':
            # Debug preview only. Use the game's own ending scene after menu init.
            steps(g,MAIN)
            st=bytearray(g.state())
            base=0x21000
            assert struct.unpack_from('<I',st,base+0x18)[0]==4
            struct.pack_into('<IIII',st,base+0x18,11,0,0,0)
            st[base+0x16fcc+0x2d]=1
            g.state(bytes(st))
        elif start.startswith('save='):
            raw=(root/(start[5:]+'.sav')).read_bytes()
            assert len(raw) in (512,8192)
            backing=raw
            c.memmove(g.lib.retro_get_memory_data(0),raw,len(raw))
        elif start!='fresh':
            file=root/start
            entry=json.loads((file.parent/'log.json').read_text())[int(file.name)]
            assert entry['sha']==digest
            if file.with_suffix('.sav').exists():
                backing=file.with_suffix('.sav').read_bytes()
                assert len(backing) in (512,8192)
                c.memmove(g.lib.retro_get_memory_data(0),backing,len(backing))
            st=file.with_suffix('.state').read_bytes()
            if len(backing)==8192 and len(st)==0x61240:
                # A libretro 512-byte save mask wins over preloaded backing.
                # Recreate this checkpoint from its complete EEPROM seed.
                seed,history=seq(root,start)
                assert seed.startswith('save=')
                raw=(root/(seed[5:]+'.sav')).read_bytes()
                assert len(raw)==8192
                c.memmove(g.lib.retro_get_memory_data(0),raw,len(raw))
                for step in history:advance(g,step)
                assert g.screen().tobytes()==Image.open(file.with_suffix('.png')).convert('RGB').tobytes()
            else:g.state(st)
        sheet=Image.new('RGB',(4*240,176*((len(inputs)+3)//4)))
        for i,step in enumerate(inputs):
            advance(g,step)
            p=out/('%03d'%i);frame=g.screen()
            frame.save(p.with_suffix('.png'))
            p.with_suffix('.state').write_bytes(g.state())
            # Restoring a libretro state can mask persistent memory. Export the
            # emulator's active unswapped EEPROM chunk, including 8 KiB saves.
            st=p.with_suffix('.state').read_bytes()
            raw=save(g)
            if len(st) in (0x61240,0x63040):
                kind,n,src=struct.unpack_from('<III',st,0x61000)
                assert kind==2 and n in (512,8192) and src+n<=len(st)
                raw=st[src:src+n]+backing[n:]
                backing=raw
            if len(raw) in (512,8192):p.with_suffix('.sav').write_bytes(raw)
            x=240*(i%4);y=176*(i//4)
            sheet.paste(frame,(x,y+16));ImageDraw.Draw(sheet).text((x,y),str(i)+' '+step)
            log.append(dict(start=start,input=step,file=p.name+'.png',sha=digest,build=build,save=sha(raw)))
            (out/'log.json').write_text(json.dumps(log,indent=1))
        sheet.save(out/'sheet.png')
    finally:g.close()
if __name__=='__main__':
    root,batch,start,commands=sys.argv[1:5]
    if '--add' in sys.argv:archive(Path(root),batch,start,commands)
    else:test(Path(root),batch,start,commands)
