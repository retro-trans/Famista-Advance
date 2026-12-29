"""Build a labelled contact sheet from original mGBA captures. No resampling."""
from pathlib import Path
from PIL import Image,ImageDraw
from build import VERSION,LAYOUT
import sys,json
CASES=[
('season','00','Main menu', 'menu008',[16,30,80,24]),
('season','11','Season standings','standings0000',[88,32,144,16]),
('season','15','Individual awards','awards000',[8,16,80,128]),
('exhibition','07','Starting pitcher','lineupPitch',[96,16,136,16]),
('exhibition','16','Substitution menu','time',[120,40,32,24]),
('exhibition','18','Pinch hitter','subBat',[88,16,144,16]),
('standard','01','Standard track','page09',[8,104,216,48]),
('advanced','12','Advanced track','page10',[8,104,216,48]),
('advanced','19','Pitching instructions','drill000',[24,104,192,48]),
('standard','29','Expulsion','page34',[8,104,216,48]),
('preview','page44','Finale (preview)','page44',[8,104,216,48]),
('save','loaded','Cold boot with EEPROM','options000',[0,0,240,160]),
('match','play420','Scoreboard','runs000',[184,104,48,16]),
('tabletop','17','Tabletop','tabletop004',[88,64,64,32]),
('link','03','Cable prompt','popup000',[40,48,160,64])]
# Native screen coordinates in the logged 0.1.1 playthrough.
TEST_CASES=[
('seasonQA','008','English title','title000',[0,0,240,120]),
('seasonQA','009','Menu wallpaper','wall000',[0,0,240,160]),
('exhibitionQA','041','Chunichi','dragons000',[160,16,40,24]),
('seasonQA','049','Season date','fixture000',[40,0,160,16]),
('seasonQA','074','Other games','otherParks',[8,24,64,16]),
('seasonQA','196','Newspaper','newspaper',[184,0,56,16]),
('seasonQA','197','Batting','boxStats000',[88,24,136,16]),
('seasonQA','198','Pitching','boxStats001',[72,24,168,16]),
('seasonQA','223','Head to head','versus000',[64,16,16,16]),
('defenseQA','050','Throw points','fieldScore001',[8,72,24,16]),
('hitQA','047','Batting target','action20',[16,32,48,16]),
('raceQA','048','Timer','raceTime000',[216,72,16,16]),
('creditsQA','009','Studio (preview)','studio',[0,0,240,160]),
('creditsQA','028','Banner (preview)','champions',[31,22,189,29]),
('creditsQA','050','End card (preview)','ending000',[72,24,96,96])]
REVIEW_CASES=[
('ex','008','Title','title000',[0,0,240,120]),
('ex','041','Club name','team003',[40,104,64,24]),
('ex','048','Order','batOrder001',[54,124,32,32]),
('ex','068','Substitutions','subWall000',[0,0,240,160]),
('league','171','Relief','subWall000',[0,0,240,160]),
('ex','107','3-run homer','homeRun9',[95,0,64,64]),
('league','074','Other games','otherParks',[16,24,48,16]),
('league','196','Newspaper','dateline001',[104,0,56,8]),
('league','229','Individual awards','awards000',[8,16,224,128]),
('bat','013','Uppercase','keyboard000',[24,56,152,80]),
('bat','014','Lowercase','keyboard001',[24,56,152,80]),
('mixed','006','Numbers','keyboard002',[24,56,152,80]),
('roll','009','Staff (preview)','staff33',[122,144,64,16]),
('roll','028','Banner (preview)','champions',[31,22,189,29]),
('roll','050','End card (preview)','ending000',[72,24,96,96])]
def main(write):
    root=Path('work/ui')
    ix=json.loads(LAYOUT.read_text())
    sheet=Image.new('RGB',(800,1016),'#101827')
    draw=ImageDraw.Draw(sheet)
    draw.text((16,10),'FAMISTA ADVANCE    /    ENGLISH    /    '+VERSION+'    /    mGBA',fill='#a6cdf3')
    rows=[]
    run=Path(sys.argv[sys.argv.index('--run-dir')+1]) if '--run-dir' in sys.argv else None
    cases=REVIEW_CASES if run and (run/'league').exists() else TEST_CASES
    for i,(group,file,title,r,rect) in enumerate(cases if run else CASES):
        assert any(k['id']==r for k in ix['records']),r
        if run:
            log=json.loads((run/group/'log.json').read_text())
            assert log[int(file)]['sha']==ix['output_sha256']
            path=run/group/(file+'.png')
        else:path=sorted(root.glob('*-v'+VERSION+'-'+group))[-1]/(file+'.png')
        f=Image.open(path)
        assert f.size==(240,160)
        x=16+264*(i%3);y=38+195*(i//3)
        draw.text((x,y),title,fill='#f1f5fa')
        draw.text((x+156,y),r,fill='#7adcc3')
        sheet.paste(f,(x,y+17))
        rows.append(dict(route=group,label=title,record=r,path=path.as_posix(),screenRect=rect))
    print(rows[0],rows[-1])
    if write:
        d=root/('v'+VERSION)
        d.mkdir(exist_ok=True)
        sheet.save(d/'overview.png')
        (d/'screens.json').write_text(json.dumps(dict(rom=ix['output_sha256'],screens=rows),indent=2),'utf8')
if __name__=='__main__':main('--write' in sys.argv)
