"""Memory, source lookup, page preview, and save/load checks for AN7J."""
import argparse,ctypes as c,json,struct,time
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from play import Core
from tiles import state,decode,grid
from build import ROM,LAYOUT,sha,block,source,VERSION,read,POOL,TABLE
MAIN='120 120 120 start a a a a start:75 a:65'
BEFORE='120 120 120 start a a a a start:75 a:65 down down a a r r a a a a a a a a a a a a a'
GAME='120 120 120 start a a a a start:75 a:65 up a down left left left left down down down right right b a:100 down a a a a a a a a a a a a a:180 start 100'
OPTIONS='120 120 120 start a a a a start:75 a:65 up a down left left left left down down down right right b a:100'
def steps(g,seq):
    for step in seq.split():
        key,_,delay=step.partition(':')
        if key.isdigit():g.run(int(key))
        else:g.run(4,key);g.run(int(delay or 40))
def new(data=None):
    g=Core(ROM,data);g.run(1);return g
def folder(label):
    d=Path('work/ui')/(time.strftime('%m%d-%H%M%S')+'-'+str(time.time_ns()%1000000)+'-v'+VERSION+'-'+label)
    d.mkdir();return d
def save(g):
    return c.string_at(g.lib.retro_get_memory_data(0),g.lib.retro_get_memory_size(0))
def eeprom(d):
    g=new();steps(g,OPTIONS);raw=save(g)
    assert len(raw)==512 and len(set(raw))>1
    g.screen().save(d/'saved.png')
    (d/'settings.sav').write_bytes(raw)
    steps(g,'a');ref=g.screen();g.close()
    g=new()
    assert g.lib.retro_get_memory_size(0)>=len(raw)
    c.memmove(g.lib.retro_get_memory_data(0),raw,len(raw))
    steps(g,MAIN+' up a')
    f=g.screen();f.save(d/'loaded.png')
    assert save(g)==raw and np.array_equal(np.array(f)[48:160,64:224],np.array(ref)[48:160,64:224])
    g.close();print('EEPROM cold load OK')
def preview(rom,ids,d):
    g=new();steps(g,BEFORE);st=g.state();g.screen().save(d/'before.png');g.close()
    states=Path('work/emulator/states')
    states.mkdir(exist_ok=True,parents=True)
    (states/('v'+VERSION+'-academy-confirm-'+sha(rom)[:8]+'.state')).write_bytes(st)
    sheet=Image.new('RGB',(4*240,80*((len(ids)+3)//4)))
    for j,i in enumerate(ids):
        assert 0<=i<48
        buf=bytearray(rom)
        buf[TABLE:TABLE+4]=rom[TABLE+4*i:TABLE+4*i+4]
        g=new(bytes(buf));g.state(st);steps(g,'a:500')
        frame=g.screen();g.close()
        frame.save(d/('page%02d.png'%i))
        # Verify every lit glyph pixel in the actual academy textbox.
        actual=np.min(np.asarray(frame)[104:152,8:224],axis=2)>225
        expected=np.zeros_like(actual)
        for k,row in enumerate(read(rom,i)[1]):
            line=np.hstack([grid(decode(rom[POOL+v*128:POOL+(v+1)*128]),2)[:,:12] for v in row if type(v)==int])
            expected[k*16:k*16+16,:line.shape[1]]=line==1
        if not np.array_equal(expected,actual):raise ValueError(('pixel mismatch',i,int(np.sum(expected!=actual))))
        x=j%4*240;y=j//4*80
        ImageDraw.Draw(sheet).text((x+4,y),'page%02d'%i)
        sheet.paste(frame.crop((0,96,240,160)),(x,y+16))
    sheet.save(d/'pages.png');print(len(ids),'page pixel checks passed')
def match(d):
    g=new();steps(g,GAME)
    sheet=Image.new('RGB',(960,1600))
    for i in range(800):
        g.run(3,'a');g.run(20)
        if i%20==0:
            f=g.screen();sheet.paste(f,(i//20%4*240,i//80*160))
            f.save(d/('play%03d.png'%i))
            (d/('play%03d.state'%i)).write_bytes(g.state())
    g.close();sheet.save(d/'match.png')
def inspect(p,rs,b,rom):
    st=state(p)
    v=st['vram'];visible={}
    for r in rs:
        data=block(rom,r)
        if 'pointer' in r:
            row=read(rom,int(r['id'][4:]))[1][0]
            data=b''.join(rom[POOL+v*128:POOL+v*128+128] for v in row if type(v)==int)
        elif r.get('codec'):
            from compression import unpack
            data=unpack(rom,r['offset'])[0]
        if len(data)>=96 and len(set(data[:96]))>4:
            pos=v.find(data[:96])
            if pos>=0:visible[r['id']]=hex(0x6000000+pos)
    print('VRAM prefix matches (includes preloaded records)',visible)
    print(dict(zip(['r%d'%i for i in range(13)]+['sp','lr','pc'],map(hex,struct.unpack_from('<16I',p.read_bytes(),32)))))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('command',choices=['record','preview','save','match','state','trace'])
    ap.add_argument('value',nargs='?',default='all')
    args=ap.parse_args()
    ix=json.loads(LAYOUT.read_text())
    rom=ROM.read_bytes();_,b=source()
    assert sha(rom)==ix['output_sha256']
    rs=ix['records']
    if args.command=='record':
        r=next(r for r in rs if r['id']==args.value)
        print(json.dumps(r,indent=2))
        assert sha(block(rom,r))==r['output_sha256']
    elif args.command=='state':inspect(Path(args.value),rs,b,rom)
    elif args.command=='trace':
        g=new();steps(g,MAIN)
        for i in range(30):
            g.run(1,args.value if i<4 else '')
            regs=struct.unpack_from('<16I',g.state(),32)
            print(i,'pc lr r0 r1',*(hex(regs[k]) for k in (15,14,0,1)))
        g.close()
    else:
        d=folder(args.command);print(d,flush=True)
        if args.command=='preview':preview(rom,range(48) if args.value=='all' else [int(args.value)],d)
        if args.command=='save':eeprom(d)
        if args.command=='match':match(d)
if __name__=='__main__':main()
