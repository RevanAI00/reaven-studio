import os
from datetime import timedelta
from library import selection,START,SLOTS
from world import episode,selected
from unittest.mock import patch
import publish
seen=set()
for n in range(1,800):
    day=START+timedelta(days=n)
    batch=[selection(k,day)[0] for k in (*SLOTS,'world')]
    assert len(set(batch))==4 and not seen.intersection(batch)
    seen.update(batch)
    assert selected(n)==selection('world',day)
    assert len(episode(n)[0])<88
assert len(seen)==3196
for n in (0,800):
    try:selected(n)
    except ValueError:pass
    else:raise AssertionError('repeat')
with patch.dict(os.environ,dict(GITHUB_REPOSITORY='RevanAI00/reaven-studio',GITHUB_REF='refs/heads/main',GITHUB_EVENT_NAME='schedule',REAVEN_DAY='2027-01-02')):
    with patch.object(publish,'claim',side_effect=[True,False]) as claim,patch.object(publish,'publish') as send:
        publish.deliver('world')
        publish.deliver('world')
        claim.assert_called_with('daily-world','2027-01-02')
        send.assert_called_once_with('world')
print('799 days x 4 unique slots, duplicate prevented')
