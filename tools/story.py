from pathlib import Path
import struct,hashlib,json
import numpy as np
from tiles import decode,encode,grid,ungrid
TABLE=0x1d3268
FONT=0x275844
FONT_PTR=0x1c6bac
BASE=0x8000000
# Keep row boundaries synced with the 16-column font contact sheet.
CHARS=''.join([
'　あいうえおかきくけこさしすせそ',
'たちつてとなにぬねのはひふへほま',
'みむめもやゐゆゑよらりるれろわを',
'んー　がぎぐげござじずぜぞだぢづ',
'でどばびぶべぼぱぴぷぺぽぁぃぅぇ',
'ぉゃゅょっゔ、。「」　アイウエオ',
'カキクケコサシスセソタチツテトナ',
'ニヌネノハヒフヘホマミムメモヤヰ',
'ユヱヨラリルレロワ　ン　　ガギグゲ',
'ゴザジズゼゾダヂヅデドバビブベボ',
'パピプペポァィゥェォャュョッヴ',
'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?',
'…☆◎▽連打続配分障害物画面下負',
'走気指定方向巧力金色得点以上残時',
'間逆黒失敗投返高速限爆弾数種類入',
'当強球長発巻込十野塾目若者達技術',
'与場所集生努根性標進人誰大手完全',
'叩鬼瓦弱言次々雨浴死語程選択確実',
'能伸凡可退学付特持急仕今過酷練習',
'逃開始赤回厳状況信来事件彼笑出守',
'備驚同思初違証明突然自由撃放何勝',
'道閉塁示両険悪雰囲異記録奇跡緊張',
'軽見動別臆揮少不満認差足痛感納結',
'果受屈辱意味直他終度立決恥成績表',
'対告安顔情最良社会貼越甘変関係許',
'世界飛助態一前口'])
def read(rom,i):
    x=struct.unpack_from('<I',rom,TABLE+4*i)[0]-BASE
    assert 0<=x<len(rom)-2
    a=x; lines=[]; line=[];tokens=[]
    while a<x+512:
        v=struct.unpack_from('<H',rom,a)[0];a+=2
        if v==0x8000:
            assert not line
            return x,lines,tokens,rom[x:a]
        if v==0x8001:
            lines.append(line);line=[];tokens.append('br')
        elif v==0x8002:
            n=struct.unpack_from('<H',rom,a)[0];a+=2
            line.append('{%d}'%n);tokens.append(n)
        else:
            assert v<0x8000
            line.append(v)
    raise ValueError(i)
def jp(lines):
    return [''.join(CHARS[v] if type(v)==int else v for v in l) for l in lines]

import re
from font import ink,width,paint
POOL=0x400000
TEXT=0x480000
def put(rom,offset,payload):
    assert offset>=0 and offset+len(payload)<=len(rom)
    rom[offset:offset+len(payload)]=payload
def compose(line,bank):
    seq=[]
    for word in re.split(r'({\d+})',line):
        if not word:continue
        if word.startswith('{'):
            seq.extend([0x8002,int(word[1:-1])])
            continue
        w=width(word)+2
        page=np.zeros((16,((w+11)//12)*12),dtype='u1')
        paint(page,word,1,4,h=8,box=(0,0,w,16))
        for x in range(0,w,12):
            tile=np.zeros((16,16),dtype='u1')
            tile[:,:12]=page[:,x:x+12]
            v=encode(ungrid(tile))
            if v not in bank:bank[v]=456+len(bank)
            seq.append(bank[v])
    if sum(v>=456 and v<0x8000 for v in seq)>18:raise ValueError(line)
    return seq+[0x8001]
def insert(rom,script,report):
    bank={};pos=TEXT
    put(rom,FONT_PTR,struct.pack('<I',BASE+POOL))
    put(rom,POOL,rom[FONT:FONT+456*128])
    assert len(script)==48
    for i,en in enumerate(script):
        x,lines,tokens,raw=read(rom,i)
        seq=sum((compose(line,bank) for line in en.split('|')),[])+[0x8000]
        data=struct.pack('<%dH'%len(seq),*seq)
        put(rom,pos,data)
        put(rom,TABLE+4*i,struct.pack('<I',BASE+pos))
        a,l,t,r=read(rom,i)
        assert (a,t,r)==(pos,tokens,data),(i,t,tokens)
        assert [[v for v in row if type(v)==str] for row in lines]==[[v for v in row if type(v)==str] for row in l]
        report.append(dict(id='page%02d'%i,source=x,sha256=hashlib.sha256(raw).hexdigest(),
            offset=pos,size=len(data),en=en,pointer=TABLE+i*4,controls=tokens,
            widths=[sum(type(v)==int for v in row)*12 for row in l],limit=216))
        pos=(pos+len(data)+3)&~3
    assert POOL+(456+len(bank))*128<=TEXT
    for tile,i in bank.items():put(rom,POOL+128*i,tile)
    return len(bank),pos



def name_grids(source):
    # Each slot is a name-font index, shared by the keyboard and the save format.
    _,rows,_,raw=read(source,50)
    assert len(rows)==5 and all(len(row)==15 for row in rows)
    assert rows[0][0]==198 and rows[2][0]==172 and rows[4][0]==224
    for order in ((0,1,2,3,4),(2,3,0,1,4),(4,0,1,2,3)):
        codes=sum((rows[n]+[0x8001] for n in order),[])+[0x8000]
        data=struct.pack('<81H',*codes)
        assert len(data)==len(raw)
        yield data
