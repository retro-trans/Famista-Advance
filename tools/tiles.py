import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
import struct
def decode(data):
    n=np.frombuffer(data,'u1').reshape(-1,8,4)
    return np.stack([n&15,n>>4],axis=-1).reshape(-1,8,8)
def encode(a):
    a=a.astype('u1')
    return (a[...,::2]|a[...,1::2]<<4).tobytes()
def grid(t,w):
    return t.reshape(-1,w,8,8).transpose(0,2,1,3).reshape(-1,8*w)
def ungrid(a):
    return a.reshape(len(a)//8,8,-1,8).transpose(0,2,1,3).reshape(-1,8,8)
def pal(img):
    return Image.fromarray(np.array([0,55,114,159,182,224,240,255,116,184,210,90,130,185,205,255],'u1')[img])
def dump(data,start,n,w=32,mag=1):
    a=grid(decode(data[start:start+n*32]),w)
    return pal(a).resize((a.shape[1]*mag,len(a)*mag),0)
def state(file):
    d=Path(file).read_bytes()
    assert d[16:23]==b'FAMISTA' and len(d) in (0x61240,0x63040)
    return dict(io=d[0x400:0x800],palette=d[0x800:0xc00],oam=d[0xc00:0x1000],vram=d[0x1000:0x19000],iwram=d[0x19000:0x21000],ewram=d[0x21000:0x61000])
def bg(st,i):
    ctrl=struct.unpack_from('<H',st['io'],8+i*2)[0]
    v=st['vram']
    a=((ctrl>>8)&31)*2048
    return (ctrl>>2&3)*16384,np.frombuffer(v[a:a+2048],'<u2').reshape(32,32)
