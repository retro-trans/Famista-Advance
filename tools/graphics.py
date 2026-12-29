from tiles import *
from font import paint,lines,width
from story import BASE,put
import json,hashlib
LANG=Path('work/translation/en')
def pics(rom,report,verify=False):
    from compression import headlines
    ui=json.loads((LANG/'ui.en.json').read_text('utf-8-sig'))
    headlines(rom,report,ui)
    names=sum(json.loads(Path('work/glossary/rosters.json').read_text('utf-8-sig')),[])
    assert len(names)==400
    def record(k,i,x,data,s,w,h,**kw):
        old=bytes(rom[x:x+len(data)])
        report.append(dict(id=k+'%03d'%i,source=x,offset=x,size=len(data),en=s,
            sha256=hashlib.sha256(old).hexdigest(),box=[w,h],**kw))
        put(rom,x,data)
    def draw(k,x,w,h,fg,edge,*,strings=None,split=0,style='',mag=1,ht=8):
        for i,s in enumerate(ui[k] if strings is None else strings):
            pos=x+i*w*h*32;src=rom[pos:pos+w*h*32]
            if not s:
                if k=='hint':assert not any(src)
                continue
            if split:
                a=np.hstack([grid(decode(src[:32*split*h]),split),grid(decode(src[32*split*h:]),w-split)])
            else:a=grid(decode(src),w).copy()
            if style=='menu':
                a[3:22,6:74]=np.array([4]+[3]*17+[2],dtype='u1')[:,None]
                # Remove any shadow that extends into the frame.
                a[3:21,5:75]=np.array([4]+[3]*17,dtype='u1')[:,None]
                a[21,5:75]=2
                paint(a,s,10,6,box=(5,2,70,20),h=16,scale=min(2,67/width(s)),shadow=1)
                a[3:8][a[3:8]==10]=9
            elif style=='team':
                a.fill(0)
                for j,word in enumerate(s.split('|')):
                    paint(a,word,fg,None,h=8,box=(0,7+8*j,64,8))
                m=a==fg
                edge_mask=np.lib.stride_tricks.sliding_window_view(np.pad(m,1),(3,3)).any(axis=(2,3))
                a[edge_mask & ~m]=edge
            elif style=='cols':
                a.fill(0)
                for j,word in enumerate(s.split()):paint(a,word,1,4,box=(24*j,0,24,16),h=9)
            elif style=='yes':
                a[:,3:-3]=a[:,3:4]
                paint(a,s,15,1,h=10,scale=1.55)
            elif style=='focus':
                a[:,3:-3]=a[:,3:4]
                paint(a,s,15,1,h=9)
            elif style=='bar':
                a=grid(decode(rom[x:x+1280]),20).copy()
                paint(a,s,6,1,box=(6,0,148,15),h=10,scale=1.15)
                for j in range(7,14):a[j,a[j]==6]=max(3,5-(j-7)//2)
            elif style=='train':
                a[:,3:-3]=a[:,3:4]
                paint(a,s,15,1,h=10,box=(3,0,w*8-6,16),scale=1.1)
            elif style=='dh':
                a[:,3:-3]=np.array([2,3,4,4,5,6,6,6,6,6,6,6,7,8,8,1],dtype='u1')[:,None]
                paint(a,s,15,9,h=10,scale=1.25)
                a[8:10][a[8:10]==15]=10
                a[10:][a[10:]==15]=11
            else:
                a.fill(0)
                lines(a,s,(15 if i%2 else 13) if style=='hint' else fg,edge,h=ht,scale=mag)
            if split:data=encode(ungrid(a[:,:split*8]))+encode(ungrid(a[:,split*8:]))
            else:data=encode(ungrid(a))
            assert len(data)==len(src)
            record(k,i,pos,data,s,w*8,h*8,split=split)
    draw('menu',0x5cef8,10,4,10,6,split=8,style='menu')
    draw('headers',0x22a81c,20,2,6,1,style='bar')
    draw('hint',0x23416c,16,2,13,11,style='hint',ht=9)
    draw('team',0x24e3a4,8,3,3,5,style='team')
    draw('dh',0x258514,8,2,15,9,style='dh')
    draw('player',0x1d7b90,6,2,1,4,strings=names,ht=9)
    draw('styles',0x265ba4,7,2,15,1,ht=9)
    draw('course',0x6a928,8,2,15,1,split=4,style='train',strings=ui['training'][:6])
    draw('skill',0x6b528,6,2,15,1,split=4,style='train',strings=ui['training'][6:])
    draw('role',0x247720,4,2,1,4,strings=['Start','Middle','Close'])
    draw('pos',0x2473dc,1,2,1,4,strings=['P','C','1','2','3','S','L','C','R','H','B','R',''])
    draw('hand',0x247f6c,2,2,1,4,strings=['R','L','R','L','S'])
    def patchmap(key,i,x,y,w,h,capacity,s,fn,first=0):
        m=np.frombuffer(rom[y:y+2*w*h],'<u2').reshape(h,w).copy()
        idx=m&1023
        assert idx.max()<capacity
        t=decode(rom[x:x+32*capacity])[idx.ravel()]
        for bit,axis in [(1024,2),(2048,1)]:
            mask=(m.ravel()&bit)!=0
            t[mask]=np.flip(t[mask],axis)
        a=grid(t,w)
        fn(a,m)
        # Rebuild referenced characters in the allocated portion of the original bank.
        bank={}
        data=bytearray(rom[x:x+capacity*32])
        for j,t in enumerate(ungrid(a)):
            q=encode(t)
            if first and not any(q):n=0
            else:
                if q not in bank:
                    n=first+len(bank)
                    if n>=capacity:raise ValueError((key,i,n,capacity))
                    bank[q]=n;put(data,n*32,q)
                n=bank[q]
            m.flat[j]=(int(m.flat[j])&0xf000)|n
        put(rom,y,m.tobytes())
        record(key,i,x,data,s,8*w,8*h,map=y,tiles=len(bank),capacity=capacity)
        assert np.array_equal(a,grid(decode(data)[(m&1023).ravel()],w))
    def textlines(a,s,fg,edge,start=0,step=16,limit=None,ht=8):
        for j,l in enumerate(s.split('|')):
            paint(a,l,fg,edge,box=(0,start+j*step,limit or a.shape[1],step),h=ht)
    for i,s in enumerate(ui['popup']):
        x,y=[struct.unpack_from('<I',rom,k+4*i)[0]-BASE+4 for k in (0x1d0470,0x1d04e0)]
        def popup(a,m):
            a[8:56,5:-5]=3
            textlines(a[:,8:-8],s,15,1,8)
        patchmap('popup',i,x,y,20,8,struct.unpack_from('<I',rom,x-4)[0]//32,s,popup)
    def creation(a,m):
        a.fill(0)
        for j,s in enumerate(ui['creation']):textlines(a,s,13,11,j*32)
    patchmap('createHelp',0,0x270658,0x2732bc,18,64,355,ui['creation'],creation,1)
    def options(a,m):
        a.fill(0)
        rr=iter(ui['rules'])
        def label(x,y,w,title=False):
            region=m[y:y+2,x:x+w]
            col=int(region.max())&0xf000
            region[:]=col
            paint(a,next(rr),2,1,box=(x*8,y*8,w*8,16),h=9,scale=1.2 if title else 1)
        label(6,0,18,True)
        for j in range(7):label(1,6+2*j,6)
        for j,spans in enumerate([[(8,5),(15,6),(22,6)],[(8+4*q,4) for q in range(5)],
                [(10,6),(20,6)],[(10,6),(20,6)],[(8,5),(14,7),(22,6)],
                [(8,5),(15,6),(22,6)],[(10,6),(20,6)]]):
            for x,w in spans:label(x,6+2*j,w)
        paint(a,'EXIT',2,1,box=(8,24,48,16),h=9)
        m[3:5,1:7]=0x2000
    patchmap('options',0,0x2535b0,0x257888,30,20,219,ui['rules'],options,26)
    def helps(a,m):
        a.fill(0);m[:]=0x2000
        for j,s in enumerate(ui['ruleHelp']):textlines(a[:,:144],s,2,1,j*32)
    patchmap('optionsHelp',0,0x2535b0,0x257d3c,30,32,497,ui['ruleHelp'],helps,219)


    # Sprites and maps shared by pre-game and substitution screens.
    for i,label in enumerate(['Last','First']):
        x=0x59c88+512*i
        a=grid(decode(rom[x:x+512]),4).copy()
        # Keep the original ball and bats, clear the caption, then leave a
        # gutter below the team labels which extend to scanline 127.
        if i:a[:12]=0
        else:a[11:]=0
        a[5:]=a[:-5].copy()
        a[:5]=0
        paint(a,label,15,1,box=(0,17 if not i else 4,32,12),h=9)
        record('batOrder',i,x,encode(ungrid(a)),label,32,32)
    for i,label in enumerate(['Turf Field','Dirt Field','Namco Dome']):
        x=0x640a4+4608*i
        t=decode(rom[x:x+3072])
        a=np.hstack([grid(t[:64],8),grid(t[64:],4)])
        # Stadium nameplate covers the old lettering, preserving the ballpark sprite.
        left=[10,23,15][i]
        a[8:24,left:-left]=15;a[9:23,left+1:-left-1]=1
        paint(a,label,14,15,box=(left,8,96-2*left,16),h=10,scale=1.2)
        record('park',i,x,encode(ungrid(a[:,:64]))+encode(ungrid(a[:,64:])),label,96,64)
    def season(a,m):
        for j,n in enumerate([10,30,60,140]):
            r=a[j*16:(j+1)*16,64:120]
            r[:,3:-3]=np.array([3,9,8,8,7,6,6,6,6,6,6,6,5,4,4,2],dtype='u1')[:,None]
            paint(r,str(n)+' Games',13,1,h=9)
    patchmap('length',0,0x2684d0,0x268bd4,16,8,56,['10 Games','30 Games','60 Games','140 Games'],season,1)
    for i,label in enumerate(['Pinch Hit','Relief','Pinch Run','Defense','Pinch Hit','Pinch Run']):
        x=0x2b04d0+i*384
        a=grid(decode(rom[x:x+384]),6).copy()
        a[2:14,3:45]=10;a[14,3:45]=9
        paint(a,label,2,1,h=9)
        record('pause',i,x,encode(ungrid(a)),label,48,16)
    shared={}
    for game,(base,mx,my) in enumerate([(0x21f008,0x2215b0,0x220f2c),(0x2b131c,0x2b54cc,0x2b4fc8)]):
        def region(k,addr,u,v,w,s,fn):
            idx=np.frombuffer(rom[addr:addr+1280],'<u2').reshape(20,32)[v:v+2,u:u+w]&1023
            a=grid(decode(rom[base:base+0x3000])[idx.ravel()],w)
            fn(a)
            payload={}
            for n,t in zip(idx.ravel(),ungrid(a)):
                x=base+32*int(n)
                if x in payload:assert payload[x]==encode(t)
                payload[x]=encode(t)
            for x,q in payload.items():
                assert shared.setdefault(x,q)==q,(k,x)
                put(rom,x,q)
            report.append(dict(id=('sub' if game else 'lineup')+k,source=base,offset=min(payload),en=s,
                tiles=list(payload),mapOffset=addr,rect=[u*8,v*8,w*8,16]))
        def stats(a,cols):
            for l,r,s in cols:
                a[2:15,l:r]=12
                paint(a,s,8,6,box=(l,1,r-l,14),h=8)
        pitch=[(2,15,'T'),(16,47,'ERA'),(48,79,'Role'),(80,96,'Def'),(96,134,'Speed')]
        bat=[(6,15,'B'),(16,39,'AVG'),(40,55,'HR'),(56,79,'RBI'),(80,87,'S'),(88,95,'A'),(96,143,'Defense')]
        for k,addr,col,w,cols in [('Pitch',mx,12,17,pitch),('Bat',my,11,18,bat)]:
            region(k,addr,col,2,w,[c[2] for c in cols],lambda a:stats(a,cols))
        def back(a):
            a[3:14,3:29]=np.array([7,7,6,5,5,5,5,5,5,4,3],dtype='u1')[:,None]
            paint(a,'Back',14,12,h=8)
        region('Back',mx,25,17,4,'Back',back)
        for k,u,v,s in [('Drop',16,7,'Drop'),('Curve',12,11,'Move'),('Speed',16,15,'Speed')]:
            def meter(a):
                a[2:14,3:30]=3
                paint(a,s,9,5,h=8,box=(1,0,22,16) if k in ['Drop','Curve'] else (0,0,32,16))
            region(k,mx,u,v,4,s,meter)
            if k=='Curve':region('MoveR',mx,20,11,4,s,meter)
        if game:
            def relief(a):
                a[:]=np.tile(grid(decode(rom[base+32*0xc0:base+32*0xc1]+rom[base+32*0xc7:base+32*0xc8]),1),(1,4))
                paint(a,'Relief',6,1,h=8)
            region('Relief',mx,13,0,4,'Relief',relief)
        else:
            for k,addr,s in [('Hit',my,'Choose fielders'),('Throw',mx,'Choose a pitcher')]:
                def head(a):
                    a[:]=np.tile(grid(decode(rom[base+32*0xb3:base+32*0xb4]+rom[base+32*0xb6:base+32*0xb7]),1),(1,14))
                    paint(a,s,6,1,h=10,scale=1.15)
                region(k,addr,2,0,14,s,head)


    draw('highlight',0xbdfe4,6,2,2,1,split=4,style='focus',strings=['Pinch Hit','Relief','Pinch Run','Defense'])
    draw('subTitle',0x2b131c+0xcd*32,6,2,6,1,strings=['PH','PR','Defense'],ht=9)
    draw('subPosition',0x2b131c+0x103*32,1,2,14,12,strings=['O','P','C','1','2','3','S','L','C','R','H'])
    draw('subHand',0x2b131c+0x119*32,2,2,14,12,strings=['L','R','S','L','R'])
    draw('subRole',0x2b131c+0x12d*32,4,2,14,12,strings=['Start','Middle','Close'])


    draw('choice',0x68bdc,6,2,15,1,split=4,style='yes',strings=['No','Yes'])
    draw('createType',0x2656a0,2,2,15,1,strings=['P','C','1B','2B','3B','SS','OF','R','L','S'])
    draw('pitchStats',0x26b114,3,2,1,4,strings=['ERA','W','L','SV','SP','PCT','K','G','IP','CG','R','ER','H','HR','BB+'])
    draw('batStats',0x26bc58,3,2,1,4,strings=['AVG','HR','RBI','SB','OBP','H','TB','2B','3B','GW','K','BB+','SH','SF','DP'])
    for i,s in enumerate([['G','W','L','T','PCT','GB','Left'],['AVG','HR','SB','SH','R','RA','ERA']]):
        draw('standings'+str(i),[0x290498,0x2909dc][i],21,2,1,4,strings=[' '.join(s)],style='cols')
    def awards(a,m):
        for i,name in enumerate(titles):
            row=a[16+i*16:32+i*16,8:88]
            row[:,3:-2]=np.array([3,9,8,8,7,6,6,6,6,6,6,6,5,4,4,2],dtype='u1')[:,None]
            paint(row,name,13,1,h=9)
        # Six offscreen unit sprites are copied into populated award rows.
        for j,label in enumerate(['SP','HR','','', 'W','+']):
            unit=a[64+16*j:80+16*j,240:256]
            unit.fill(0)
            if label:paint(unit,label,13,1,h=9)
    titles=['Batting','Homers','RBIs','Steals','Wins','ERA','Relief','Ks']
    patchmap('awards',0,0x269084,0x26a208,32,20,140,titles,awards,1)
    def widget(key,ids,s,fill):
        addr=0x26da44
        tiles=decode(rom[addr:addr+0x1340])
        a=grid(tiles[ids],len(ids)//2)
        if fill:
            a[:,3:-3]=a[:,3:4]
            a[2:14,3:-3]=np.array([6,6,5,4,4,4,4,4,4,4,3,3],dtype='u1')[:,None]
        else:a[:,2:-2]=a[:,:1]
        paint(a,s,15,13,h=8)
        off=[addr+32*n for n in ids]
        for x,t in zip(off,ungrid(a)):put(rom,x,encode(t))
        report.append(dict(id=key,source=addr,offset=off[0],tiles=off,en=s,box=[len(ids)*4,16]))
    from story import name_grids,read
    for j,(s,keys) in enumerate(zip(['ABC','abc','123'],list(name_grids(rom)))):
        record('keyboard',j,read(rom,48+j)[0],keys,s,152,80,keyboard=48+j)
        widget('keys'+str(j),list(range(50+j*8,58+j*8)),s,True)
    widget('keyBack',[10,11,12,13,19,20,21,22],'Back',True)
    widget('throws',[93,94,97,98],'T',False)
    widget('bats',[95,96,99,100],'B',False)
    widget('ability',list(range(105,117)),'Pitching',True)
    widget('done',list(range(129,137)),'Done',True)
    # First 96 tiles form 3 blocks, remaining visible line has six 32x16 chunks.
    drills=[
        'Aim for the targets.|The number on the panel|is the score you get.',
        'Points go to the pitch you used.|Each pitch tops out at 15 pts.',
        'Stars give you good luck.|Skulls bring bad luck.|Aim carefully!',
        'Catch the ball and throw it|home as fast as you can.',
        'Catch it on the fly or dive|for extra points. Quick throws|home score more, too.',
        'Time bombs are worth big points!|An explosion costs you time,|so throw it back fast.',
        'Hit in the direction shown|for contact points. Longer hits|earn more power points.',
        'Watch for gold balls!|Earn contact points on one|to get extra time.',
        'A miss costs you time.|Stay focused!']
    for i,s in enumerate(drills):
        a=np.zeros((48,192),dtype='u1')
        textlines(a,s,1,4,ht=9)
        x=0xd0e68+i*0x1500
        data=bytearray(0x1500)
        for j in range(3):put(data,j*1024,encode(ungrid(a[:32,j*64:j*64+64])))
        for j in range(6):put(data,0xe00+j*256,encode(ungrid(a[32:,j*32:j*32+32])))
        record('drill',i,x,data,s,192,48)
    def running(a,m):
        a.fill(0)
        textlines(a,how,1,4,ht=9)
    how='Tap A and B repeatedly to run.|Keep it up too long and you tire out.|Pace yourself.|Press Up on the D-pad to jump|and Down to slide.|Dodge the obstacles!|Your rival runs at the bottom.|Win for a bonus. Good luck!'
    patchmap('running',0,0x2910cc,0x2931d0,28,18,264,how,running,1)
    from sprites import frames
    def composite(key,i,parts,a,s):
        pieces=[]
        for x,y,w,h,p in parts:
            q=encode(ungrid(a[y:y+h*8,x:x+w*8]))
            put(rom,p,q);pieces.append([p,len(q)])
        report.append(dict(id=key+str(i),source=pieces[0][0],offset=pieces[0][0],pieces=pieces,en=s,box=list(a.shape[::-1])))
    story=[r['en'] for r in json.loads((LANG/'story.en.json').read_text('utf-8-sig'))]
    for i,(a,parts) in enumerate(frames(rom,0x1d1870)):
        j=[13,14,15,16,39][i]
        s=story[j]
        s=__import__('re').sub(r'{\d+}','',s).replace('|',' ')
        import textwrap
        s='|'.join(textwrap.wrap(s,36 if i!=4 else 45))
        a.fill(0);lines(a,s,1,4,h=10)
        composite('teaser',j,parts,a,s)
    for i,((a,parts),s) in enumerate(zip(frames(rom,0x1d1790),['On your mark','Ready','Go!','Finish','You lose!','You win!'])):
        a.fill(0);paint(a,s,2,1,h=14,scale=1.5)
        composite('race',i,parts,a,s)
    staff=list(frames(rom,0x1d18a8))
    for i,last,s in [(2,3,'Producer'),(4,5,'Director'),(6,6,'Design'),(7,8,'Programming'),(9,10,'Art Director'),
                     (11,12,'Graphics'),(13,13,'Sound'),(14,15,'Promotion'),(16,17,'Package Design'),
                     (18,19,'Special Thanks'),(20,22,'Executive Producer'),(23,25,'Quality Control'),(26,26,'Debugging')]:
        w=sum(a.shape[1] for a,_ in staff[i:last+1])
        overlay=np.zeros((16,w),dtype='u1')
        paint(overlay,s,1,4,h=9)
        parts=[];left=0
        for a,pp in staff[i:last+1]:
            parts.extend([(x+left,y,r,h,p) for x,y,r,h,p in pp])
            left+=a.shape[1]
        composite('credit',i,parts,overlay,s)

    for group,k,labels in [
        ('call',0x1d562c,dict(enumerate(['Play Ball!','Side Out!','Time!','Game Over!','Strike!','Ball!','Walk!',
                          'Hit by|Pitch','Safe!','Out!','Fair!','Foul!','Ground-Rule|Double','Infield|Fly']))),
        ('shift',0x1d56d4,{1:'CON',2:'Power',9:'In',10:'Deep',11:'Right',12:'Left',21:'Bunt'}),
        ('result',0x1d569c,dict(enumerate(['HP','BB','P','C','1B','2B','3','SS','LF','CF','RF','B',
                                        'Sw','G','L','F','DP','FC','E','F','H','WP','2B','3B','HR','Str',
                                        'B','H','P','C','1B','2B','3B','SS','LF','CF','RF','Power','BB']))),
        ('action',0x1d57d0,{0:'Start!',1:'Finish!',20:'Left',21:'Center',22:'Right'}),
        ('chance',0x1d5824,{10:'Chance Ball!'}),
        ('link',0x1d5840,dict(enumerate(['Press START.','Please wait.','Link failed.','Press START to|play again.'])))]:
        for i,(a,parts) in enumerate(frames(rom,k)):
            if i not in labels:continue
            s=labels[i]
            if group in ('call','action') and len(a)==32:
                a.fill(0)
                lines(a,s,6,2,h=12 if '|' in s else 15,scale=1.65,shadow=1)
                for y in range(32):a[y,a[y]==6]=6-min(3,max(0,(y%(16 if '|' in s else 32)-(3 if '|' in s else 9))//3))
            elif group=='link':
                a[1:-1,2:-2]=3
                lines(a,s,15,1,h=10,scale=1.35)
            else:
                j=1 if group=='shift' and i in [1,2] else 0
                a[1+j:15-j,2:-2]=np.linspace(10 if group=='result' and 28<=i<=36 else 5,
                                             7 if group=='result' and 28<=i<=36 else 2,14-2*j,dtype='u1')[:,None]
                paint(a,s,13 if group=='action' else 15,1,h=9)
            composite(group,i,parts,a,s)

    for j,(n,w,s) in enumerate([(31,2,'T-'),(35,2,'sec'),(43,3,'Aim'),(53,5,'Distance'),
                                (85,2,'L'),(89,2,'R'),(93,2,'Dr'),(101,2,'V')]):
        a=np.zeros((16,w*8),dtype='u1')
        paint(a,s,15 if j<4 else 2,1 if j<4 else 8,h=9)
        record('clock',j,0x2ab944+32*n,encode(ungrid(a)),s,w*8,16)
    # Field and arm share the top right tile. Keep that tile empty.
    a=np.zeros((16,24),dtype='u1')
    paint(a,'Fld',15,1,h=9,box=(0,0,16,16))
    record('fieldScore',0,0x2ac284,encode(ungrid(a)),'Fld',24,16)
    a.fill(0)
    paint(a,'Arm',15,1,h=9,box=(0,0,18,16))
    a[:,:16]=np.delete(a[:,:18],[8,13],axis=1)
    a[:,16:]=0
    assert not a[:8,16:].any()
    record('fieldScore',1,0x2ac344,encode(ungrid(a)[[0,1,3,4,5]]),'Arm',24,16)
    draw('raceTime',0x28f1e8,2,2,15,1,strings=['sec'],ht=9)
    def license_screen(a,m):
        a[112:128,:]=0
        a[128:144,98:]=0
        paint(a,'Licensed by NPB',12,None,box=(8,112,224,16),h=8)
        paint(a,'Official stats',12,None,box=(99,128,125,16),h=8)
    patchmap('license',0,0x2935e8,0x29492c,32,20,154,'Licensed by NPB|Official stats',license_screen,1)

    for j,(n,w,s) in enumerate([(85,1,':'),(86,3,'Top'),(89,2,'Bot')]):
        a=np.zeros((8,w*8),dtype='u1')
        paint(a,s,1,4,h=6)
        record('inning',j,0x29edc4+32*n,encode(ungrid(a)),s,w*8,8)
    ids=[3,4,5,6,9,10,11,12,15,16,17,18]
    a=grid(decode(rom[0x2b00d0:0x2b04d0])[ids],4)
    a[3:20,:28]=4
    paint(a,'TIME',12,1,h=12,box=(0,2,28,19))
    off=[0x2b00d0+32*i for i in ids]
    for x,t in zip(off,ungrid(a)):put(rom,x,encode(t))
    report.append(dict(id='time',source=off[0],offset=off[0],tiles=off,en='TIME',box=[32,24]))
    for j,addr in enumerate([0x2f3ea4,0x2f58e4]):
        labels=[str(v) for v in range(1,11)]+([] if j else ['11','12','R'])
        draw('score'+str(j),addr,2,2,14,3,strings=labels,ht=10,mag=1.45)
    a=grid(decode(rom[0x2f3484:0x2f3604]),6)
    a[1:15,1:15]=1
    paint(a,'R',3,14,h=10,scale=1.6,box=(0,0,16,16))
    record('runs',0,0x2f3484,encode(ungrid(a)),'R H E',48,16)
    a=grid(decode(rom[0x6c300:0x6c380]),2)
    a[2:13,3:12]=1
    paint(a,'F',8,None,h=8,scale=1.4,box=(3,2,10,11))
    record('fail',0,0x6c300,encode(ungrid(a)),'F',16,16)
    # Independently animated characters. Keep original frame sizes, centers and palette.
    for i,(a,parts) in enumerate(frames(rom,0x1d5680)):
        label={0:'2-',1:'3-',2:'H',3:'4',4:'ME',5:'UN',6:'O',7:'R',8:'RUN',9:'RUN',20:'HR'}.get(i)
        if not label:continue
        from lettering import homer
        homer(a,i)
        composite('homeRun',i,parts,a,label)
    # Tabletop has its own calls. A byte-identical bank travels to the second GBA.
    for i,label in enumerate(ui['tabletop']):
        if not label:continue
        h=12 if i<17 or '|' in label else 20
        a=np.zeros((32,64),dtype='u1')
        lines(a,label,6,2,h=h,scale=1.75,shadow=1)
        for y in range(32):
            a[y,a[y]==6]=6-min(3,max(0,(y%(16 if '|' in label else 32)-(3 if '|' in label else 9))//3))
        q=encode(ungrid(a))
        x=0xe12a0+i*1024;y=0x3dd938+i*1024
        assert rom[x:x+1024]==rom[y:y+1024]
        for key,addr in [('tabletop',x),('clientCall',y)]:
            record(key,i,addr,q,label,64,32)
    # Copy additional exact matches only, never relocate any part of the client.
    original=next(Path('.').glob('Famista Advance (Japan).gba')).read_bytes()
    for r in report.copy():
        if r['id'] not in (['shift'+str(i) for i in range(9,13)]+['homeRun'+str(i) for i in range(10)]+['link'+str(i) for i in range(4)]):continue
        x=r['offset'];n=sum(t[1] for t in r['pieces'])
        old=original[x:x+n]
        y=original.index(old,0x3bcec8)
        assert original.count(old,0x3bcec8)==1 and rom[y:y+n]==old
        record('client'+r['id'],0,y,rom[x:x+n],r['en'],*r['box'])

    people=json.loads(Path('work/glossary/staff.json').read_text('utf-8-sig'))
    assert [e['frame'] for e in people]==[j for j in range(29,55) if j!=43]
    for e in people:
        i=e['frame']
        parts=[];w=0
        for a,pp in staff[i:i+(2 if i==42 else 1)]:
            parts.extend([(x+w,y,r,h,p) for x,y,r,h,p in pp])
            w+=a.shape[1]
        a=np.zeros((16,w),dtype='u1')
        s=e['en']
        # Two rows for names that would otherwise lose a stroke at native resolution.
        if width(s)>w-2:
            first,last=s.split()
            for j,name in enumerate((first,last)):
                paint(a,name,1,None,h=8,box=(0,8*j,w,8))
            mask=a==1
            padded=np.pad(mask,1)
            edge=np.lib.stride_tricks.sliding_window_view(padded,(3,3)).any(axis=(2,3))
            a[edge & ~mask]=4
        else:paint(a,s,1,4,h=9)
        composite('staff',i,parts,a,s)
    from lettering import title,wallpaper,scenes,end_card
    record('ending',0,0x8f91c,end_card(),'The End',96,96)
    patchmap('title',0,0x244a70,0x246af4,32,32,260,'FAMISTA ADVANCE',title,1)
    patchmap('wall',0,0x1fd534,0x1fdc38,32,32,56,'FAMISTA ADVANCE',wallpaper,1)
    # In-game substitutions use a separate background and a 61-tile budget.
    patchmap('subWall',0,0x2b4320,0x2b5ed4,32,32,61,'FAMISTA ADVANCE',wallpaper,1)
    scenes(rom,report)

    draw('decision',0x24caf4,2,2,1,4,strings=['W','L','S','HR'])
    draw('otherScores',0x24d13c,7,2,1,4,strings=['Other Games'])
    for i,(x,y,t) in enumerate([(0x2287e8,0x228928,'Batting'),(0x228ba8,0x228ca8,'Pitching')]):
        a=grid(decode(rom[x:x+256]+rom[y:y+256]),8)
        a[a<=3]=5
        paint(a,t,1,None,h=10,scale=1.35)
        q=encode(ungrid(a))
        put(rom,x,q[:256]);put(rom,y,q[256:])
        report.append(dict(id='boxHeader'+str(i),source=x,offset=x,pieces=[[x,256],[y,256]],en=t,box=[64,16]))
    for i,(x,w,cols) in enumerate([(0x24ccf8,17,[(2,'AB'),(2,'R'),(2,'H'),(2,'RBI'),(2,'SB'),(2,'BB'),(2,'HR'),(3,'AVG')]),
                (0x24d300,22,[(3,'IP'),(2,'BF'),(3,'Pit'),(2,'H'),(2,'K'),(2,'BB'),(2,'R'),(2,'ER'),(3,'ERA')])]):
        a=np.zeros((16,w*8),dtype='u1')
        start=0
        for n,label in cols:
            paint(a,label,1,4,h=9,box=(start,0,n*8,16))
            start+=8*n
        record('boxStats',i,x,encode(ungrid(a)),[l for n,l in cols],w*8,16)

    draw('versus',0x290f20,2,2,1,4,strings=['vs'])
    draw('inningHalf',0x2f55e4,2,2,3,14,strings=['T','B'])
    draw('scoreEnd',0x2f56e4,2,2,3,14,strings=['F',''])
    def pair(key,x,y,w,a,label):
        q=encode(ungrid(a)); n=w*32
        put(rom,x,q[:n]);put(rom,y,q[n:])
        report.append(dict(id=key,source=x,offset=x,pieces=[[x,n],[y,n]],en=label,box=[w*8,16]))
    def paired_bg(key,x,y,w,label,fill,fg,edge):
        a=grid(decode(rom[x:x+w*32]+rom[y:y+w*32]),w)
        a[1:15,:]=fill
        paint(a,label,fg,edge,h=9)
        pair(key,x,y,w,a,label)
    paired_bg('otherParks',0x2f3024,0x2f31e4,6,'Scores',1,10,14)
    # Yellow Tigers monogram in the four score, season and HUD banks.
    for j,x in enumerate([0x233bc4,0x29fe44,0x2f3924,0x2f78a4]):
        a=grid(decode(rom[x:x+128]),2)
        assert set(np.unique(a))<={0,4,5,12,13}
        a[1:15,1:15]=12
        a[2:5,2:14]=5
        a[5:12,6:10]=5
        a[12:14,4:12]=5
        record('tigersIcon',j,x,encode(ungrid(a)),'T',16,16)
    a=np.zeros((16,80),dtype='u1')
    for j,t in [(0,'G'),(2,'Rd'),(3,'/')]:paint(a,t,6,1,box=(16*j,0,16,16),h=11)
    record('fixture',0,0x26a72c,encode(ungrid(a)),'G /',80,16)
    draw('japanSeries',0x26ae2c,9,2,5,1,strings=['Japan Series'],ht=10)
    a=np.zeros((16,72),dtype='u1')
    paint(a,'Playoff',5,1,box=(0,0,56,16),h=10)
    paint(a,'W',5,1,box=(56,0,16,16),h=10)
    pair('postSeason',0x26a72c+37*32,0x26a72c+47*32,9,a,'Playoff W')
    # Newspaper masthead, dateline and small runs column.
    paired_bg('newspaper',0x227d08,0x227e48,7,'NamSport',1,1,15)
    for j,(x,w,t) in enumerate([(0x227b28,8,'Daily Namco'),(0x227c28,7,'200X Ed.')]):
        a=grid(decode(rom[x:x+w*32]),w)
        a[:7]=10
        paint(a,t,2,None,h=8)
        record('dateline',j,x,encode(ungrid(a)),t,w*8,8)
    a=grid(decode(rom[0x228448:0x228488]+rom[0x2286c8:0x228708]),2)
    a[1:15,:15]=10
    paint(a,'R',3,None,h=10)
    pair('newsRuns',0x228448,0x2286c8,2,a,'R')

    x=0x5a6f4
    a=np.hstack([grid(decode(rom[x:x+512]),4),grid(decode(rom[x+512:x+640]),1)])
    a[13:23,1:38]=1
    paint(a,'Chunichi',13,None,h=8,box=(1,13,37,10))
    record('dragons',0,x,encode(ungrid(a[:,:32]))+encode(ungrid(a[:,32:])),'Chunichi',40,32,split=4)
