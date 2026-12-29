"""Headless mGBA harness. No sound device. Run with 64-bit Python."""
import ctypes as c,sys,time
from pathlib import Path
from PIL import Image
import numpy as np
from ctypes import c_int as I,c_uint as U,c_void_p as P,c_size_t as Z,c_char_p as S,c_bool as B
class Game(c.Structure):
    _fields_=[('path',S),('data',S),('size',Z),('meta',S)]
class Desc(c.Structure):
    _fields_=[('flags',c.c_uint64),('ptr',P),('offset',Z),('start',Z),('select',Z),('disconnect',Z),('len',Z),('name',S)]
class Map(c.Structure):
    _fields_=[('desc',c.POINTER(Desc)),('count',U)]
class Core:
    def __init__(self,path,data=None):
        self.mem={}
        self.lib=l=c.CDLL(str(Path('work/emulator/mgba_libretro.dll').resolve()))
        self.cb=[]
        self.pad=self.fmt=0
        def hook(name,fn,ret,*types):
            cb=c.CFUNCTYPE(ret,*types)(fn)
            self.cb.append(cb)
            getattr(l,'retro_set_'+name)(cb)
        def env(cmd,data):
            if cmd==10:
                self.fmt=I.from_address(data).value
                return True
            if cmd==0x10024 or cmd==36:
                m=Map.from_address(data)
                for d in m.desc[:m.count]:
                    if d.ptr:self.mem[d.start]=(d.ptr+d.offset,d.len)
                return True
            return cmd in (11,16,18,35,37,42)
        def video(p,w,h,stride):
            if p:self.frame=(c.string_at(p,h*stride),w,h,stride)
        hook('environment',env,B,U,P)
        hook('video_refresh',video,None,P,U,U,Z)
        hook('audio_sample',lambda *_:None,None,c.c_short,c.c_short)
        hook('audio_sample_batch',lambda p,n:n,Z,P,Z)
        hook('input_poll',lambda:None,None)
        hook('input_state',lambda port,dev,idx,key:(self.pad>>key)&1,c.c_short,U,U,U,U)
        for fn in (l.retro_load_game,l.retro_unserialize,l.retro_serialize):fn.restype=B
        l.retro_unserialize.argtypes=l.retro_serialize.argtypes=[P,Z]
        l.retro_init()
        self.rom=path.read_bytes() if data is None else data
        assert l.retro_load_game(c.byref(Game(str(path.resolve()).encode(),self.rom,len(self.rom),None)))
        l.retro_get_memory_data.restype=P
        l.retro_get_memory_size.restype=Z
        l.retro_serialize_size.restype=Z
    def run(self,n,key=''):
        self.pad=sum(1<<'b y select start up down left right a x l r'.split().index(k) for k in key.split('+') if k)
        for _ in range(n):self.lib.retro_run()
    def screen(self):
        data,w,h,s=self.frame
        if self.fmt==1:return Image.frombytes('RGB',(w,h),data,'raw','BGRX',s)
        return Image.frombytes('RGB',(w,h),data,'raw','BGR;16' if self.fmt==2 else 'BGR;15',s)
    def state(self,data=None):
        n=self.lib.retro_serialize_size()
        if data is not None:
            assert self.lib.retro_unserialize(data,len(data))
        else:
            buf=c.create_string_buffer(n)
            assert self.lib.retro_serialize(buf,n)
            return buf.raw
    def read(self,addr):
        return c.string_at(*self.mem[addr])
    def close(self):
        self.lib.retro_unload_game()
        self.lib.retro_deinit()

def play(path,steps,save=False):
    g=Core(path)
    g.run(1)

    out=Path('work/ui')/(time.strftime('%m%d-%H%M%S')+'-'+str(time.time_ns()%1000000)+'-'+path.stem)
    if save:out.mkdir()
    frames=[]
    for step in steps:
        if step.startswith('@'):g.state(Path(step[1:]).read_bytes());continue
        key,_,delay=step.partition(':')
        if key.isdigit():g.run(int(key))
        else:g.run(4,key);g.run(int(delay or 40))
        frame=g.screen()
        frames.append(frame)
        if save:
            name=out/('%02d_%s'%(len(frames),step.replace(':','-')))
            frame.save(str(name)+'.png')
            Path(str(name)+'.state').write_bytes(g.state())
    cols=min(len(frames),4)
    sheet=Image.new('RGB',(240*cols,160*((len(frames)+cols-1)//cols)))
    for i,f in enumerate(frames):sheet.paste(f,(i%cols*240,i//cols*160))
    if save:sheet.save(out/'sheet.png')
    print(out,g.fmt,len(g.state()))
    g.close()
    return sheet
if __name__=='__main__':
    args=sys.argv[1:]
    save='--save' in args
    if save:args.remove('--save')
    path=next(Path('.').glob('*.gba')) if args[0]=='jp' else Path(args[0])
    play(path,args[1:],save)
