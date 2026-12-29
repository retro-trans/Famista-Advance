"""Allow-list export of the English script. Default is a dry run."""
import json,sys
from pathlib import Path
LANG=Path('work/translation/en')
def export(rows,write=False):
    clean=[{k:r[k] for k in ('id','sha256','scene','en')} for r in rows]
    assert len(clean)==48 and all(r['en'].isascii() for r in clean)
    out=json.dumps(clean,indent=2,ensure_ascii=True)+'\n'
    if write:(LANG/'story.en.json').write_text(out,'utf8')
    return clean
if __name__=='__main__':
    rows=json.loads((LANG/'story.json').read_text('utf-8-sig'))
    print(len(export(rows,'--write' in sys.argv)), 'pages')
