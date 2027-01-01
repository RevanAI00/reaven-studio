from season import SHORTS,SPECIAL,INSERTS
assert len(SHORTS)==40 and len(SPECIAL)==len(INSERTS)==201
assert len({title for title,label in SPECIAL.values()})==201
from datetime import timedelta
from library import START,selection,stories,extras,SLOTS
from editions import BY_SCRIPT,EDITIONS,FICTION_LABEL
original={text for seq in stories.values() for text in seq}
assert len(original)==30 and len(EDITIONS)==len(BY_SCRIPT)==970
assert len(set(BY_SCRIPT.values()))==970
assert not original.intersection(BY_SCRIPT)
assert all(40<=len(t.split())<=60 and len(name)<88 for name,t in EDITIONS)
seen=set()
for i in range(400):
    for topic in SLOTS:
        text,url=selection(topic,START+timedelta(days=i))
        assert text not in seen and text!=extras['parable'][0]
        if text in SPECIAL:
            assert SPECIAL[text][1]==url
        elif text in BY_SCRIPT:
            assert url==FICTION_LABEL
        else:
            assert text in stories[topic] and bool(url)==(topic!='parable')
        seen.add(text)
assert len(seen)==1200 and len(seen|{extras['parable'][0]})==1201
try:selection('moon',START+timedelta(days=400))
except RuntimeError:pass
else:raise AssertionError('Unexpected repeat')
print('400 days, 1200 unique slots and one archive')
