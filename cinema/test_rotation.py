from datetime import timedelta
from library import START,selection,stories,extras,SLOTS
from editions import BY_SCRIPT,EDITIONS,FICTION_LABEL
original={text for seq in stories.values() for text in seq}
assert len(original)==30 and len(EDITIONS)==len(BY_SCRIPT)==970
assert len(set(BY_SCRIPT.values()))==970
assert not original.intersection(BY_SCRIPT)
assert all(40<=len(t.split())<=60 and len(name)<88 for name,t in EDITIONS)
seen=set()
for i in range(333):
    for topic in SLOTS:
        text,url=selection(topic,START+timedelta(days=i))
        assert text not in seen and text!=extras['parable'][0]
        if text in BY_SCRIPT:
            assert url==FICTION_LABEL
        else:
            assert text in stories[topic] and bool(url)==(topic!='parable')
        seen.add(text)
assert len(seen)==999 and len(seen|{extras['parable'][0]})==1000
try:selection('moon',START+timedelta(days=333))
except RuntimeError:pass
else:raise AssertionError('Unexpected repeat')
print('333 days, 999 unique slots and one archive')
