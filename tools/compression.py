"""ROM-local inventory of standard GBA BIOS LZ77 (type 0x10) streams."""
import re
def unpack(b,x):
    if b[x]!=16:raise ValueError(x)
    n=int.from_bytes(b[x+1:x+4],'little')
    if not 32<=n<=262144:raise ValueError(n)
    a=bytearray()
    j=x+4
    while len(a)<n:
        flags=b[j];j+=1
        for k in range(8):
            if flags&(128>>k):
                t=b[j]*256+b[j+1];j+=2
                dist=1+(t&4095)
                for _ in range(3+(t>>12)):a.append(a[-dist])
            else:
                a.append(b[j]);j+=1
            if len(a)>=n:break
    if len(a)!=n:raise ValueError(n)
    return bytes(a),j
def scan(b):
    end=0
    for m in re.finditer(rb'\x10(?=..[\x00-\x03])',b,re.S):
        x=m.start()
        if x<end or x%4:continue
        try:data,j=unpack(b,x)
        except (ValueError,IndexError):continue
        if j-x>=len(data) or len(data)<128:continue
        end=j
        yield x,j,data

def pack(s):
    a=bytearray((len(s)*256+16).to_bytes(4,'little'))
    i=0
    while i<len(s):
        flags=len(a);a.append(0)
        for bit in range(7,-1,-1):
            if i==len(s):break
            for n in range(min(18,len(s)-i),2,-1):
                j=s.rfind(s[i:i+n],max(0,i-4096),i+n-2)
                if j<0:continue
                a[flags]|=1<<bit
                a.extend((((n-3)<<12)|(i-j-1)).to_bytes(2,'big'))
                i+=n
                break
            else:a.append(s[i]);i+=1
    return bytes(a)
def headlines(rom,report,ui):
    import struct,hashlib
    from tiles import grid,decode,encode,ungrid,np
    from font import lines,paint,width
    gaps={12:(81,116),18:(107,140),21:(107,140),22:(100,133),23:(90,125),24:(92,125)}
    for key,src,w in [('news',0x376ba0,20),('banner',0x382b94,7)]:
        size=struct.unpack_from('<I',rom,src)[0]
        assert size==len(ui[key])
        for i,offset in enumerate(struct.unpack_from('<%dI'%size,rom,src+4)):
            x=src+offset
            raw,end=unpack(rom,x)
            assert len(raw)==(1920 if w==20 else 2240)
            a=grid(decode(raw),w)
            col=np.bincount(a.flatten(),minlength=16)
            fg=7 if col[7]>col[4] else 4
            edge=11 if col[11]>col[10] else 10
            a.fill(0)
            s=ui[key][i]
            if w==20:
                if i in gaps:
                    l,r=gaps[i];pre,post=s.split('{n}')
                    paint(a[:,:l],pre,fg,edge,h=14,scale=min(1.8,(l-2)/width(pre)))
                    paint(a[:,r:],post,fg,edge,h=14,scale=1.5)
                    assert not a[:,l:r].any()
                else:paint(a,s,fg,edge,h=16,scale=min(2,(158/width(s))))
            else:
                for j,l in enumerate(s.split('|')):
                    y=40-len(s.split('|'))*11+22*j
                    paint(a,l,fg,edge,box=(0,y,56,22),h=18,scale=min(2.2,54/width(l)))
            data=encode(ungrid(a))
            q=pack(data)
            if len(q)>end-x:raise ValueError((key,i,len(q),end-x))
            rom[x:x+len(q)]=q
            assert unpack(rom,x)[0]==data
            report.append(dict(id=key+'%02d'%i,offset=x,source=x,size=len(q),en=s,box=list(a.shape[::-1]),
                sha256=hashlib.sha256(raw).hexdigest(),codec='LZ10',limit=end-x))
