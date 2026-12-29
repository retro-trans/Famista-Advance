from tiles import *
SIZES=[(1,1),(2,2),(4,4),(8,8),(2,1),(4,1),(4,2),(8,4),(1,2),(1,4),(2,4),(4,8)]
def frames(b,ptr):
    header,idx,_,anchor,data,_,_=struct.unpack_from('<7I',b,ptr)
    header,idx,anchor,data=[x-0x8000000 for x in (header,idx,anchor,data)]
    count,nt=struct.unpack_from('<II',b,header+4)
    for i in range(count):
        f=anchor+struct.unpack_from('<I',b,idx+4*i)[0]
        parts=[]
        for j in range(b[f]):
            _,k,x,y,n=struct.unpack_from('<BBhhH',b,f+12*j)
            w,h=SIZES[k&15]
            parts.append((x,y,w,h,data+n*32))
        if not parts:
            yield np.zeros((1,1),dtype='u1'),[];continue
        l=min(x[0] for x in parts);top=min(x[1] for x in parts)
        parts=[(x-l,y-top,w,h,p) for x,y,w,h,p in parts]
        a=np.zeros((max(y+h*8 for x,y,w,h,p in parts),max(x+w*8 for x,y,w,h,p in parts)),dtype='u1')
        for x,y,w,h,p in parts:
            a[y:y+8*h,x:x+8*w]=grid(decode(b[p:p+w*h*32]),w)
        yield a,parts
