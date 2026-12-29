"""Cold-boot smoke tests. Use --run to write new captures."""
import sys
from debug import *
def capture(seq,cols=4,name='test'):
 d=folder(name);g=new()
 a=Image.new('RGB',(240*cols,160*((len(seq)+cols-1)//cols)))
 for j,step in enumerate(seq):
    steps(g,step)
    f=g.screen()
    f.save(d/('%02d.png'%j));(d/('%02d.state'%j)).write_bytes(g.state())
    a.paste(f,(j%cols*240,j//cols*160))
 g.close()
 (d/'steps.json').write_text(json.dumps(seq))
 print(d);a.save(d/'sheet.png')
routes={
 'standard':[BEFORE+' a:500'+' a:500'*9,'a:500','a:500','a:500','a:500','a:300']+(['a:450']*5+['a:4000']+['a:380']*3)*3,
 'advanced':[BEFORE,'a:500']+['a:500']*9+['down','a:500']+['a:400']*10+['a:150','a:100','a:170','a:220','a:350'],
 'season':[MAIN,'down','a:75','a:75','a','a','a:90','down','a:80','b:80','down','a:80','b:80','down','a:80','a:80','b:80','down','a:80','b:80','down','a:80','b:80'],
 'exhibition':[MAIN]+['a']*12+['a:180','start','100','start','down','a'],
 'tabletop':[MAIN,'down down down','a:95','a:95','a:95','600']+['a']*6+['a:180','start','a:100','a:150','a:250','a','a','a','a'],
 'link':[MAIN,'a','down','a:100','a:95','600','b:60']
}
if __name__=='__main__':
    for k,seq in routes.items():
        if len(sys.argv)>1 and sys.argv[1] not in (k,'all'):continue
        print(k,len(seq),seq[:2],flush=True)
        if '--run' in sys.argv:capture(seq,name=k)
