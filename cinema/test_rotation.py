from season import SHORTS,SPECIAL,INSERTS
assert len(SHORTS)==40 and len(SPECIAL)==1401 and len(INSERTS)==201
assert len({title for title,label in SPECIAL.values()})==1401
from datetime import timedelta
from library import START,selection,stories,extras,SLOTS
from editions import BY_SCRIPT,EDITIONS,FICTION_LABEL
original={text for seq in stories.values() for text in seq}
assert len(original)==30 and len(EDITIONS)==len(BY_SCRIPT)==970
assert len(set(BY_SCRIPT.values()))==970
assert not original.intersection(BY_SCRIPT)
assert all(40<=len(t.split())<=60 and len(name)<88 for name,t in EDITIONS)
seen=set()
for i in range(800):
    for topic in SLOTS:
        text,url=selection(topic,START+timedelta(days=i))
        assert text not in seen and text!=extras['parable'][0]
        from season import LAB_TEXT
        if 1<=i<=600 and topic!='journey':
            assert LAB_TEXT[text][0]%2==int(topic=='moon')
        else:assert text not in LAB_TEXT
        if text in SPECIAL:
            assert SPECIAL[text][1]==url
        elif text in BY_SCRIPT:
            assert url==FICTION_LABEL
        else:
            assert text in original and bool(url)==(text not in stories['parable'])
        seen.add(text)
assert len(seen)==2400 and len(seen|{extras['parable'][0]})==2401
try:selection('moon',START+timedelta(days=800))
except RuntimeError:pass
else:raise AssertionError('Unexpected repeat')
print('800 days, 2400 unique slots and one archive')

from season import settings
assert len(LAB_TEXT)==1200
for i in range(1,13):
    assert len({settings(i,r) for r in range(100)})==100
