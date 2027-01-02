"""Publish allowlisted scripts once per channel. A claim survives ambiguous responses."""
import base64
import hashlib
import json
import os
import sys
import time
from pathlib import Path
import requests
from library import extras, stories, selection
from editions import BY_SCRIPT, FICTION_LABEL

env = os.environ
YT = 'UCFsuHXv6G5r9obGwZVYNScQ'
VIDEO = Path('draft.mp4')
DEST = ('youtube', 'instagram', 'tiktok')
TITLES = {
    'journey': ['العودة إلى الصخرة','أدب السؤال','عزم موسى','حين تقدر على العفو','نملة ودعاء','عند البئر','دعاء في الظلمات','حين يطول الانتظار','دعاء الفتية','قوة الاستعانة بأخيك'],
    'moon': ['من أين يأتي ضوء القمر؟','أين يختفي باقي الهلال؟','ضوء الأرض على القمر','كم أرضًا بيننا وبين القمر؟','لماذا نرى وجهًا واحدًا للقمر؟','جليد لا تراه الشمس','وزنك على القمر','سر البحار المظلمة','أسرار الفوهات','حفرة تتسع لمدينة'],
    'parable': ['الفانوس الصغير','حقيبة الحجارة','خمس دقائق','الجرّة المشقوقة','من يشعل الفوانيس؟','سباق إلى القمّة','خريطة الأخطاء','حزمة الحطب','اللحن الأول','الصوت خلف الأشجار']
}

def api(url, token, **kw):
    headers = {'Authorization':'Bearer '+token, **kw.pop('headers', {})}
    return requests.request('POST' if kw else 'GET',url,headers=headers,
                            timeout=120,allow_redirects=False,**kw)

def data(response):
    if response.status_code not in (200,201):
        raise RuntimeError('HTTP '+str(response.status_code))
    return response.json()

def gql(query, **variables):
    result = data(api('https://api.buffer.com',env['BUFFER_API_KEY'],
                      json={'query':query,'variables':variables}))
    if result.get('errors'):
        raise ValueError('Buffer query rejected')
    return result['data']

def channel(platform):
    matches = []
    for org in gql('{ account { organizations { id } } }')['account']['organizations']:
        rows = gql('query($org:OrganizationId!){channels(input:{organizationId:$org}){id name service type}}',
                   org=org['id'])['channels']
        for row in rows:
            if row['service']==platform and row['name'].lower().lstrip('@')=='reavenmedia':
                if platform=='instagram' and row['type']=='profile':
                    continue
                matches.append((org['id'],row['id']))
    if len(matches)!=1:
        raise ValueError('No unique eligible channel')
    return matches[0]

def upload(org):
    encode = lambda s: base64.b64encode(s.encode()).decode()
    size = VIDEO.stat().st_size
    if not 0<size<100000000:
        raise ValueError('Video size')
    headers = {'Tus-Resumable':'1.0.0','Content-Type':'application/offset+octet-stream',
               'Upload-Length':str(size),'Upload-Metadata':'filename '+encode('draft.mp4')+',organizationId '+encode(org)}
    with VIDEO.open('rb') as stream:
        asset=data(api('https://uploads.buffer.com/uploads',env['BUFFER_API_KEY'],headers=headers,data=stream))
    for delay in (5,10,20,40,60,60):
        if asset['status']=='ready' and asset['type']=='video':
            return asset['id']
        if asset['status']!='processing':
            break
        time.sleep(delay)
        query='{ assets(input:{organizationId:'+json.dumps(org)+',ids:['+json.dumps(asset['id'])+']}){edges{node{id status type}}}}'
        asset=gql(query)['assets']['edges'][0]['node']
    raise RuntimeError('Media unavailable')

def youtube_token():
    config=json.loads(env['YOUTUBE_OAUTH_JSON'])
    token=data(requests.post('https://oauth2.googleapis.com/token',timeout=30,allow_redirects=False,
              data={**{k:config[k] for k in ('client_id','client_secret','refresh_token')},
                    'grant_type':'refresh_token'}))['access_token']
    rows=data(api('https://www.googleapis.com/youtube/v3/channels?part=id&mine=true',token))['items']
    if [x['id'] for x in rows]!=[YT]:
        raise ValueError('Wrong channel')
    return token

def youtube(token,title,caption):
    meta={'snippet':{'title':title+' #Shorts','description':caption,'categoryId':'24'},
          'status':{'privacyStatus':'public','containsSyntheticMedia':True}}
    from urllib.parse import urlsplit
    init=api('https://www.googleapis.com/upload/youtube/v3/videos?part=snippet,status&uploadType=resumable',
             token,json=meta,headers={'X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(VIDEO.stat().st_size)})
    location=init.headers.get('Location','')
    url=urlsplit(location)
    if init.status_code!=200 or url.scheme!='https' or url.netloc not in ('www.googleapis.com','youtube.googleapis.com'):
        raise RuntimeError('Upload session rejected')
    with VIDEO.open('rb') as stream:
        response=requests.put(location,data=stream,headers={'Authorization':'Bearer '+token,'Content-Type':'video/mp4'},
                              timeout=180,allow_redirects=False)
    return data(response)['id']

def buffer(platform,cid,asset,caption):
    settings={'isAiGenerated':True}
    if platform=='instagram':
        settings.update(type='reel',shouldShareToFeed=True)
    payload={'channelId':cid,'text':caption,'assets':[{'video':{'id':asset}}],
             'mode':'shareNow','schedulingType':'automatic','aiAssisted':True,
             'metadata':{platform:settings}}
    result=gql('mutation($input:CreatePostInput!){createPost(input:$input){... on PostActionSuccess{post{id status}} ... on MutationError{message}}}',input=payload)['createPost']
    if 'post' not in result:
        raise RuntimeError('Buffer refused post')
    return result['post']['id']

def claim(platform,text):
    digest=hashlib.sha256(' '.join(text.split()).encode()).hexdigest()
    name='tags/reaven-published/'+platform+'/'+digest
    root='https://api.github.com/repos/RevanAI00/reaven-studio/git/'
    token=env['GH_TOKEN']
    # Markers record uniqueness only. Point at the current default branch tip:
    # a workflow edit can make the runner's old SHA ineligible for new refs.
    marker_sha = env['GITHUB_SHA']
    if env.get('GITHUB_ACTIONS') == 'true' and env.get('GITHUB_REF') == 'refs/heads/main':
        marker_sha = data(api(root+'ref/heads/main',token))['object']['sha']
    response=api(root+'refs',token,json={'ref':'refs/'+name,'sha':marker_sha})
    if response.status_code==201:
        return True
    if response.status_code in (409,422) and api(root+'ref/'+name,token).status_code==200:
        return False
    raise RuntimeError(f'Cannot reserve script: HTTP {response.status_code} request {getattr(response,"headers",{}).get("X-GitHub-Request-Id","unknown")}')

def publish(topic):
    text,source,*_=Path('review.txt').read_text(encoding='utf8').split('\n')
    is_fiction=text in BY_SCRIPT
    from season import SPECIAL
    if topic=='world':
        from library import START,publishing_day
        from world import episode
        if selection(topic)!=(text,source):
            raise SystemExit('World episode mismatch')
        title=episode((publishing_day()-START).days)[0]
        is_fiction=True
    elif text in SPECIAL:
        title,label=SPECIAL[text]
        if source!=label or selection(topic)!=(text,source):
            raise SystemExit('Season episode mismatch')
        is_fiction=source==FICTION_LABEL
    elif is_fiction:
        if source!=FICTION_LABEL or selection(topic)!=(text,source):
            raise SystemExit('Fiction must match the selected episode and its label')
        title=BY_SCRIPT[text]
    else:
        original=next((key for key in stories if text in stories[key]),None)
        if not original or text==extras['parable'][0] or (original!=topic and selection(topic)!=(text,source)):
            print('Review only: unlisted or previously posted')
            return
        title=TITLES[original][stories[original].index(text)]
    assets={}
    failed=[]
    for platform in DEST:
        if not env.get('YOUTUBE_OAUTH_JSON' if platform=='youtube' else 'BUFFER_API_KEY'):
            print(platform,'not connected')
            failed.append(platform)
            continue
        try:
            if platform=='tiktok':
                topic_tags='#قصص_قصيرة #قصة_وعبرة' if topic in ('journey','parable') or (topic=='moon' and not is_fiction) else '#قصص #قصص_قصيرة'
                from season import LAB_TEXT
                if text in LAB_TEXT:
                    topic_tags='#ورشة_سالم #خدع_بصرية #تجارب' if LAB_TEXT[text][0]%2==0 else '#ورشة_سالم #اختراعات #تجارب'
                if topic=='world':
                    topic_tags='#عالم_سالم #روبوت #مغامرات'
                tags=' '.join(('#fyp','#explore','#viral','#tiktok','#اكسبلور','#ترند',topic_tags,'#REAVENMEDIA'))
            else:
                tags='#قصص #قصص_قصيرة #معلومات' if topic=='moon' and not is_fiction else '#قصص #قصص_قصيرة #قصة_وعبرة'
                from season import LAB_TEXT
                if text in LAB_TEXT:
                    tags='#ورشة_سالم #خدع_بصرية #تجارب' if LAB_TEXT[text][0]%2==0 else '#ورشة_سالم #اختراعات #تجارب'
                if topic=='world':
                    tags='#عالم_سالم #روبوت #مغامرات'
            caption=title+'\n'+source+'\n'+tags
            if platform=='youtube':
                token=youtube_token()
            else:
                org,cid=channel(platform)
                if org not in assets:
                    assets[org]=upload(org)
            if not claim(platform,text):
                print(platform,'already reserved')
                continue
            identifier=youtube(token,title,caption) if platform=='youtube' else buffer(platform,cid,assets[org],caption)
            print(platform,'submitted',identifier)
        except Exception as exc:
            print(platform,'failed',type(exc).__name__)
            failed.append(platform)
    if failed:
        raise SystemExit('Check delivery before retrying: '+','.join(failed))

def deliver(topic):
    from datetime import datetime, timezone, timedelta
    event = env.get('GITHUB_EVENT_NAME')
    recovery = event == 'workflow_dispatch' and env.get('REAVEN_MODE') == 'recover-today'
    if (env.get('GITHUB_REPOSITORY') != 'RevanAI00/reaven-studio'
            or env.get('GITHUB_REF') != 'refs/heads/main'
            or not (event == 'schedule' or recovery)
            or topic not in ('journey', 'parable', 'moon', 'world')):
        raise SystemExit('Only scheduled or explicit recovery on main')
    from library import publishing_day
    day = publishing_day().isoformat()
    if not claim('daily-'+topic, day):
        print('Daily slot already reserved', day, topic)
        return
    publish(topic)

if __name__=='__main__':
    deliver(sys.argv[1])
