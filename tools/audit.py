"""Compare source and output from disk with the importer and inventory."""
import sys,collections
from build import *
from compression import scan
from sprites import frames
from PIL import Image,ImageDraw
def audit(write=False):
    path,expected,index=build()
    b=path.read_bytes();data=ROM.read_bytes()
    assert data==expected
    stored=json.loads(LAYOUT.read_text())
    assert stored==json.loads(json.dumps(index))
    items=index['records']
    lz={r['source'] for r in items if r.get('codec')}
    assets=[]
    for x,end,raw in scan(b):
        kind='translated' if x in lz else 'unclassified'
        if len(raw)==1472:kind='small animation candidate'
        if len(raw)==76736:kind='large background candidate'
        if x==0x39b978:kind='translated'
        if x==0x3ba264:kind='embedded program'
        assets.append(dict(offset=x,end=end,category=kind))
    print(collections.Counter(a['category'] for a in assets))
    images=[]
    for i,(a,parts) in enumerate(frames(b,0x1d18a8)):
        if i<29 or i>54:continue
        images.append(dict(frame=i,pieces=[[x,w*h*32] for _,_,w,h,x in parts],status='romanized',record='staff'+str(42 if i==43 else i)))
    print('Credit names',len(images),images[0])
    print('Page example',items[0]['id'],items[0]['scene'],items[0]['widths'])
    if write:
        root=Path('work/source/original')
        root.mkdir(parents=True,exist_ok=True)
        for r in items[48:]:
            if r.get('codec'):
                raw=unpack(b,r['source'])[0]
            else:raw=block(b,r)
            (root/(r['id']+'.bin')).write_bytes(raw)
        Path('work/source/assets.json').write_text(json.dumps(dict(streams=assets,credits=images),indent=1),'utf8')
        # Visual index in the same order as the 400 slot records.
        from tiles import grid,pal
        sheet=Image.new('RGB',(10*110,40*60),'#1a2230')
        pen=ImageDraw.Draw(sheet)
        players=[r for r in items if r['id'].startswith('player')]
        assert len(players)==400
        for i,r in enumerate(players):
            x=i%10*110;y=i//10*60
            pen.text((x+3,y),r['id'],fill='#a5c3e8')
            for j,image in enumerate([b,data]):
                raw=block(image,r)
                t=grid(decode(raw),6)
                sheet.paste(pal(t).resize((96,20),0),(x+3,y+14+22*j))
        sheet.save('work/source/roster-review.png')
if __name__=='__main__':audit('--write' in sys.argv)
