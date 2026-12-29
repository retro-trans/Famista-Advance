"""Proportional hand-pixelled Latin font. Columns, least significant bit at top."""
import numpy as np
from PIL import Image
import re
FONT = {
'A':'7e0909097e','B':'7f49494936','C':'3e41414122','D':'7f4141413e','E':'7f49494941',
'F':'7f09090901','G':'3e4141497a','H':'7f0808087f','I':'417f41','J':'204040403f',
'K':'7f08142241','L':'7f404040','M':'7f020c027f','N':'7f0408107f','O':'3e4141413e',
'P':'7f09090906','Q':'3e4151215e','R':'7f09192946','S':'2649494932','T':'01017f0101',
'U':'3f4040403f','V':'1f2040201f','W':'7f2018207f','X':'6314081463','Y':'0304780403','Z':'6151494543',
'a':'20545478','b':'7f444438','c':'38444444','d':'3844447f','e':'38545458','f':'087e0901',
'g':'1854a49c','h':'7f040478','i':'7d','j':'80403d','k':'7f102844','l':'3f40','m':'7c04780478',
'n':'7c040478','o':'38444438','p':'fc242418','q':'182424fc','r':'7c080404','s':'48545424',
't':'043f4440','u':'3c40407c','v':'1c2040201c','w':'3c4030403c','x':'4428102844',
'y':'1ca0a07c','z':'64544c44','0':'3e41413e','1':'427f40','2':'62514946','3':'22494936',
'4':'1814127f10','5':'27454539','6':'3e494932','7':'01710907','8':'36494936','9':'2649493e',
' ':'0000','!':'5f','?':'02015906','.':'60',',':'8060',':':'36',"'":'03','"':'030003',
'-':'080808','/':'6010080403','(':'3e41',')':'413e','+':'081c08','&':'3649552250',
'%':'6310080463','#':'147f147f14','=':'141414','*':'140814','<':'081422','>':'221408'}
def width(s):
    return sum(len(FONT[c])//2+1 for c in s)-1 if s else 0
def ink(s,w=None,h=9,scale=1):
    a=np.array([x for c in s for x in (*bytes.fromhex(FONT[c]),0)][:-1],dtype='u1')
    if len(a)==0: raise ValueError('empty text')
    a=((a[None,:]>>np.arange(8)[:,None])&1).astype('u1')
    nw=round(len(a[0])*scale)
    if w and nw>w:
        if w<width(s)*.88:raise ValueError((s,width(s),w))
        nw=w
    return np.array(Image.fromarray(a).resize((nw,h),0),dtype=bool)
def paint(a,s,fg,edge,*,box=None,h=9,scale=1,shadow=None):
    x,y,w,r=box or (0,0,a.shape[1],a.shape[0])
    pad=int(edge is not None)
    mask=ink(s,w-pad*2,h,scale)
    if h+2*pad>r:raise ValueError((s,h,r))
    u=x+(w-mask.shape[1])//2;v=y+(r-h)//2
    m=np.zeros_like(a,dtype=bool)
    m[v:v+h,u:u+mask.shape[1]]=mask
    if shadow is not None:a[np.roll(m,(2,1),(0,1))]=shadow
    if edge is not None:
        for i in (-1,0,1):
            for j in (-1,0,1):a[np.roll(m,(i,j),(0,1))]=edge
    a[m]=fg
    return mask.shape[1]
def lines(a,s,fg,edge,**kw):
    ll=s.split('|');h,w=a.shape
    for i,l in enumerate(ll):
        paint(a,l,fg,edge,box=(0,i*h//len(ll),w,h//len(ll)),**kw)
