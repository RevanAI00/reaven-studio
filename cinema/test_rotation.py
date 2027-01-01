from datetime import date, timedelta
from library import stories,selection
seen=set()
for i in range(10):
    for key in stories:
        text,url=selection(key,date(2027,1,1)+timedelta(days=i))
        assert text not in seen
        assert bool(url)==(key!='parable')
        seen.add(text)
assert len(seen)==30
print(len(seen), min(len(t.split()) for t in seen),max(len(t.split()) for t in seen))
