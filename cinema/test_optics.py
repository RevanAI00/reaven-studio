"""Exercise every catalog entry and select from all approved stories offline."""
import re
from library import stories
from editions import BY_SCRIPT
from optics import spec,Shot,pick,THEMES

def check():
    ids=set()
    for i in range(10000):
        record=spec(i)
        assert record['id']==i+1 and record['theme']==THEMES[i//100%10]
        ids.add(record['seed'])
    assert len(ids)==10000
    for i in range(0,10000,187):
        shot=Shot(i,108)
        first,last=shot.frame(0),shot.frame(1)
        assert first.size==(108,192) and first.tobytes()!=last.tobytes()
    total=0
    for scripts in [*stories.values(),BY_SCRIPT]:
        for text in scripts:
            story=re.sub('[\u064b-\u065f]','',text)
            words=story.split()
            cues=[(i*2,i*2+2,' '.join(words[i*len(words)//12:(i+1)*len(words)//12])) for i in range(12)]
            plan=pick(cues,story,24,'42')
            assert plan==pick(cues,story,24,'42')
            assert 1<=len(plan)<=3 and all(0<=a<b<=24 and 0<=i<10000 for a,b,i in plan)
            assert all(b<c for (_,b,_),(c,_,_) in zip(plan,plan[1:]))
            total+=1
    assert total==1000
    print(f'10000 shots, {total} scripts, motion and timing passed')
if __name__=='__main__':
    check()
