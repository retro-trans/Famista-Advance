"""Title, menu wallpaper, newspaper office and pennant ceremony."""
from tiles import np,decode,grid,encode,ungrid
from font import ink,paint
from compression import pack,unpack
from story import put

def grow(m,n):
    return np.logical_or.reduce([np.roll(m,(x,y),(0,1)) for x in range(-n,n+1) for y in range(-n,n+1) if x*x+y*y<=n*n+1])

def logo(a,small=False):
    h,w=a.shape
    for row,name in enumerate(('FAMISTA','ADVANCE')):
        top=([3,20] if small else [20,62])[row]
        height=([15,14] if small else [45,40])[row]
        scale=([1.55,1.6] if small else [4.12,4.38])[row]
        mask=ink(name,h=height,scale=scale)
        m=np.zeros_like(a,dtype=bool)
        for y,strip in enumerate(mask):
            x=(w-len(strip))//2+int((height//2-y)*.21)
            m[top+y,x:x+len(strip)]=strip
        if small:
            a[np.roll(grow(m,1),(2,1),(0,1))]=1
            a[grow(m,1)]=2
            a[m]=13 if row==0 else 11
        else:
            edge=grow(m,3)
            for j in range(7,-1,-1):
                a[np.roll(edge,(j,-j//3),(0,1))]=1 if j>5 else 3
            a[grow(m,2)]=10
            a[grow(m,1)]=3
            for y in range(height):
                a[top+y,m[top+y]]=[15,14,13,12,11][y*5//height] if row==0 else [10,10,9,8,7][y*5//height]
def title(a,m):
    m[:]=0x2000
    a.fill(0);logo(a[:,:240])
def wallpaper(a,m):
    m.fill(0);a.fill(7)
    stamp=np.full((40,80),7,dtype='u1');logo(stamp,True)
    for y in range(4):
        for x in range(2):
            loc=(x*128+24+64*(y%2)+np.arange(80))%256
            a[y*64+4:y*64+44,loc]=stamp

def scenes(rom,report):
    for key,x,y,s in [('studio',0x39affc,0x39c450,'FAMISTA'),('champions',0x39b978,0x39cdb0,'WE WON!')]:
        data,end=unpack(rom,x)
        m=np.frombuffer(rom[y:y+1200],'<u2').copy()
        assert m.max()<len(data)//32
        a=grid(decode(data)[m],30)
        if key=='studio':
            for v in range(21,50):
                for u in range(138,240):
                    if u not in [199,200,201]:a[v,u]=2+((u//2+v//2)%2)
            paint(a,'FAMI',6,8,h=19,box=(139,21,60,29),scale=2.3)
            paint(a,'STA',6,8,h=19,box=(202,21,38,29),scale=2.1)
        else:
            a[22:51,31:220]=1
            # The player and flying cork pass through the middle of the sign.
            paint(a,'WE',6,None,h=18,scale=2.6,box=(32,22,58,29))
            paint(a,'WON!',6,None,h=18,scale=1.6,box=(159,22,39,29))
        tiles={}
        for j,t in enumerate(ungrid(a)):
            m[j]=tiles.setdefault(encode(t),len(tiles))
        raw=b''.join(tiles)
        assert len(raw)<=len(data),(key,len(tiles))
        raw=raw.ljust(len(data),b'\0')
        q=pack(raw)
        assert len(q)<=end-x,(key,len(q),end-x)
        put(rom,x,q);put(rom,y,m.tobytes())
        assert np.array_equal(grid(decode(unpack(rom,x)[0])[m],30),a)
        report.append(dict(id=key,source=x,offset=x,size=len(q),en=s,box=[240,160],map=y,
                           capacity=len(data)//32,codec='LZ10',limit=end-x))


def end_card():
    # Four OBJ blocks at (72,24), (136,24), (72,88) and (136,88).
    a=np.zeros((96,96),dtype='u1')
    m=a.astype(bool)
    for word,top,h,scale in [('THE',9,28,3.45),('END',42,45,4.6)]:
        for y,row in enumerate(ink(word,h=h,scale=scale)):
            x=(96-len(row))//2+int((h//2-y)*.14)
            m[top+y,x:x+len(row)]=row
    border=grow(m,3)
    a[np.roll(border,3,0)]=3
    a[border]=3
    a[grow(m,1)]=5
    for y in range(96):
        a[y,m[y]]=[11,12,13,14,15,10,9,8,7,6][y//10]
    a[m & ~np.roll(m,1,0)]=15
    return b''.join(encode(ungrid(a[y:y+64,x:x+64])) for y in (0,64) for x in (0,64))


def homer(a,i):
    # The actual settled OAM coordinates at 1x differ from the sprite origins.
    # H and the round O occupy 64..91 and 92..107. ME, R and UN then
    # start at 104, 128 and 152. The small number line overlaps its next OBJ.
    a.fill(0)
    if i==20:
        paint(a,'HR',15,1,h=9)
        return
    if i==6:
        y,x=np.ogrid[:16,:16]
        d=(2*x-15)**2+(2*y-15)**2
        a[d<=245]=1
        a[d<=198]=2
        a[d<=146]=15
        for y in range(4,12):
            x=4+(y in range(6,10))
            a[y,x]=a[y,15-x]=5
        return
    word,left,w,h={
        0:('2-',7,24,29),1:('3-',7,24,29),
        2:('H',7,20,26),3:('4',4,19,29),4:('ME',5,25,26),5:('UN',5,26,26),
        7:('R',10,15,26),8:('RUN',0,32,27),9:('RUN',21,43,29)
    }[i]
    # Center the pixel-art cap height, then outline each letter in navy.
    from font import width
    thickness=(w-2)/width(word)
    mask=ink(word,h=h,scale=thickness)
    mask=mask[:np.where(mask.any(axis=1))[0][-1]+1]
    x=left+(w-mask.shape[1])//2
    y=(64-len(mask))//2
    assert 1<=x and x+mask.shape[1]<a.shape[1],(word,x,mask.shape)
    m=np.zeros_like(a,dtype=bool)
    m[y:y+len(mask),x:x+mask.shape[1]]=mask
    edge=grow(m,1)
    a[np.roll(edge,2,axis=0)]=1
    a[edge]=2
    for r in range(len(mask)):
        a[y+r,m[y+r]]=[15,14,13,12,11,10,9,8][r*8//len(mask)]
