from pathlib import Path
import json
from editions import FICTION_LABEL
root=Path(__file__).parent
sources=dict(row.split() for row in (root/'sources.txt').read_text(encoding='utf8').splitlines())
rows=[line.split('|') for part in (1,21) for line in (root/f'{part}.txt').read_text(encoding='utf8').splitlines()]
SHORTS={}
for i,(title,hook,body,cta,world,item) in enumerate(rows,1):
    label=sources.get(str(i),'لغز' if 8<=(i-1)%20<12 else FICTION_LABEL)
    SHORTS[' '.join((hook,body,cta))]=(i,title,label)
BONUS=json.loads((root/'bonus.json').read_text(encoding='utf8'))
SPECIAL={text:(title,label) for text,(_,title,label) in SHORTS.items()}
SPECIAL.update({text:(title,FICTION_LABEL) for title,text in BONUS})
# Keep first ten days and the original order. Mix in one new short per day, then alternate days.
INSERTS=dict(zip([3*d+1 for d in range(10,50)]+[3*d+1 for d in range(51,372,2)],SPECIAL,strict=True))
