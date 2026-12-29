"""Extract source-only data locally and merge the script by source hash."""
import json,hashlib,sys,struct
from pathlib import Path
from story import TABLE,BASE,read,jp
from strip_jp import LANG,export
from compression import scan
SHA='7a6aa90866b6b5e4f6577e93edd4a7140f256e7633e0bf86b5d73e4ba3ab8229'
def sha(data):return hashlib.sha256(data).hexdigest()
def source():
    path=Path('Famista Advance (Japan).gba')
    b=path.read_bytes()
    if sha(b)!=SHA:raise ValueError('Expected AN7J rev 0, SHA-256 '+SHA)
    return path,b
def records(b):
    baseline=bytearray(b)
    for i in range(51):
        x,rows,tokens,raw=read(b,i)
        data=[]
        for row in rows:
            for v in row:data.extend([v] if isinstance(v,int) else [0x8002,int(v[1:-1])])
            data.append(0x8001)
        data.append(0x8000)
        assert x%4==0
        struct.pack_into('<I',baseline,TABLE+4*i,BASE+x)
        struct.pack_into('<%dH'%len(data),baseline,x,*data)
        scene=next(name for last,name in [(6,'opening'),(8,'track choice'),(9,'standard'),(10,'advanced'),
            (12,'rules'),(16,'preview'),(19,'fielding'),(21,'pitching'),(24,'batting'),(26,'running'),
            (32,'evaluation'),(35,'expulsion'),(38,'grades'),(39,'final preview'),(44,'ending'),
            (47,'running help'),(50,'name grid')] if i<=last)
        yield dict(id='page%02d'%i,source=x,pointer=TABLE+4*i,scene=scene,sha256=sha(raw),
                   jp='|'.join(jp(rows)),controls=tokens,limit=216 if i<48 else None,
                   role='instruction' if 45<=i<48 else 'keyboard' if i>=48 else 'narration and quoted dialogue')
    assert baseline==b
def extract(write=False):
    _,b=source()
    src=list(records(b))
    local=LANG/'story.json'
    path=local if local.exists() else LANG/'story.en.json'
    old={e['id']:e for e in json.loads(path.read_text('utf-8-sig'))}
    for row in src[:48]:
        en=old[row['id']]
        assert en['sha256']==row['sha256']
        row.update(en=en['en'])
    streams=[dict(source=x,size=j-x,unpacked=len(data),sha256=sha(data)) for x,j,data in scan(b)]
    print('Source OK, byte-identical round trip.',len(src),'pages,',len(streams),'LZ candidates')
    if write:
        d=Path('work/source');d.mkdir(exist_ok=True,parents=True)
        (d/'inventory.json').write_text(json.dumps(dict(pages=src,lz=streams),ensure_ascii=False,indent=2),'utf8')
        local.write_text(json.dumps(src[:48],ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':extract('--write' in sys.argv)
