"""Famista Advance AN7J. Dry run unless --write. Run from the project root."""
import json,struct,sys,subprocess,tempfile,shutil
from pathlib import Path
from extract import records,source,sha,LANG
from story import insert,read,name_grids,compose,BASE,TABLE,FONT,FONT_PTR,TEXT,POOL
from graphics import pics
from tiles import decode,encode
from compression import unpack,pack

VERSION='0.8.0'
NAME='Famista Advance (English) v'+VERSION
OUT=Path('work/output')
ROM=OUT/(NAME+'.gba')
PATCH=OUT/('Famista-Advance-English-v'+VERSION+'.xdelta')
LAYOUT=Path('work/ui/layout.json')
def spans(r):
    if 'pieces' in r:yield from r['pieces']
    elif isinstance(r.get('tiles'),list):
        for x in r['tiles']:yield x,32
    else:
        yield r['offset'],r['size']
    if 'map' in r:yield r['map'],r['box'][0]*r['box'][1]//32
    if 'pointer' in r:yield r['pointer'],4
def block(buf,r):
    return b''.join(buf[x:x+n] for x,n in spans(r))
def verify(b,rom,items,count):
    assert len(rom)==0x800000 and rom[:192]==b[:192]
    assert (-sum(rom[160:189])-25)&255==rom[189]
    assert struct.unpack_from('<I',rom,FONT_PTR)[0]==BASE+POOL
    assert rom[POOL:POOL+456*128]==b[FONT:FONT+456*128]
    expected=bytearray(b+b'\xff'*len(b))
    used=bytearray(len(rom))
    def allow(x,n):
        assert 0<=x<x+n<=len(rom)
        if any(used[x:x+n]) and not (n==32 and r['id'] in ('lineupCurve','lineupMoveR','subCurve','subMoveR')):raise ValueError(('overlap',r['id'],hex(x),n))
        used[x:x+n]=b'\1'*n
        expected[x:x+n]=rom[x:x+n]
    allow(FONT_PTR,4)
    allow(POOL,128*(456+count))
    bank={}
    for i,r in enumerate(items):
        for x,n in spans(r):allow(x,n)
        if i<48:
            x,lines,tokens,raw=read(rom,i)
            assert x==r['offset'] and x>=TEXT and x%4==0 and tokens==read(b,i)[2]
            assert len(lines)<=3 and max(r['widths'])<=216
            seq=sum((compose(l,bank) for l in r['en'].split('|')),[])+[0x8000]
            assert struct.pack('<%dH'%len(seq),*seq)==raw
        else:
            if r.get('keyboard'):
                assert r['size']==162 and r['offset']==read(b,r['keyboard'])[0]
            elif r.get('codec'):
                x=r['offset']
                original,end=unpack(b,x)
                assert unpack(pack(original),0)[0]==original
                data,after=unpack(rom,x)
                assert len(data)==len(original) and after<=end
            else:
                for x,n in spans(r):
                    if x!=r.get('map'):
                        assert encode(decode(b[x:x+n]))==b[x:x+n]
            if 'map' in r:
                addr,n=list(spans(r))[-1]
                assert max(v&1023 for v, in struct.iter_unpack('<H',rom[addr:addr+n]))<r['capacity']
            r['sha256']=sha(block(b,r))
        r['spans']=list(spans(r))
        r['output_sha256']=sha(block(rom,r))
    for v,i in bank.items():assert rom[POOL+128*i:POOL+128*(i+1)]==v
    assert len(bank)==count
    for i,grid in enumerate(name_grids(b),48):
        x,rows,tokens,data=read(rom,i)
        assert data==grid and x==read(b,i)[0] and tokens==read(b,i)[2]
        assert sorted(sum(rows,[]))==sorted(sum(read(b,50)[1],[]))
    assert len({r['id'] for r in items})==len(items)
    assert expected==rom
def build():
    path,b=source()
    local=json.loads((LANG/'story.en.json').read_text('utf-8-sig'))
    orig=list(records(b))
    assert [(e['id'],e['sha256']) for e in local]==[(r['id'],r['sha256']) for r in orig[:48]]
    rom=bytearray(b+b'\xff'*len(b));items=[]
    count,end=insert(rom,[e['en'] for e in local],items)
    for r,t in zip(items,local):r['scene']=t['scene']
    pics(rom,items)
    # The two maps share the same bank. Exclude earlier reserved tiles from each record.
    for r in items:
        if r['id'] in ('options000','optionsHelp000'):
            skip=32*(26 if r['id']=='options000' else 219)
            r['offset']+=skip;r['size']-=skip
    verify(b,rom,items,count)
    print('Verified',len(items),'records,',count,'new cells, script end',hex(end),sha(rom))
    return path,rom,dict(version=VERSION,source_sha256=sha(b),output_sha256=sha(rom),cells=count,records=items)
def main(write):
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    path,rom,index=build()
    exe=Path('work/emulator/xdelta3.exe')
    if not exe.exists():exe=Path(shutil.which('xdelta3') or 'xdelta3')
    with tempfile.TemporaryDirectory() as tmp:
        img=Path(tmp)/ROM.name;patch=Path(tmp)/PATCH.name
        test=Path(tmp)/'reapplied.gba'
        img.write_bytes(rom)
        for mode,src,dst in [('-e',img,patch),('-d',patch,test)]:
            subprocess.run([exe,mode,*(['-A'] if mode=='-e' else []),'-s',path,src,dst],check=True)
        data=test.read_bytes()
        if data!=rom:raise ValueError('Patch did not recreate the verified ROM')
        for r in index['records']:assert sha(block(data,r))==r['output_sha256']
        print('Patch verified',patch.stat().st_size,'bytes',sha(patch.read_bytes()))
        if write:
            OUT.mkdir(exist_ok=True,parents=True)
            LAYOUT.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(img,ROM);shutil.copyfile(patch,PATCH)
            LAYOUT.write_text(json.dumps(index,indent=1)+'\n','utf8')
            print('Wrote',ROM,PATCH,LAYOUT)
if __name__=='__main__':main('--write' in sys.argv)
