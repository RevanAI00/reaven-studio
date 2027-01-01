"""Keep each continuous voice take intact and group provider word times."""
import asyncio
from pathlib import Path

def timestamp(ticks):
    secs, ms = divmod(ticks//10000, 1000)
    return f"00:{secs//60:02}:{secs%60:02},{ms:03}"

def subtitles(words):
    cues = []
    groups = []
    for w in words:
        if not groups or len(groups[-1][2])+len(w['text'])>20 or w['offset']-groups[-1][1]>3000000:
            groups.append([w['offset'],0,''])
        group = groups[-1]
        group[1] = w['offset']+w['duration']
        group[2] = (group[2]+' '+w['text']).strip()
    for i,(start,end,line) in enumerate(groups):
        cues.append(f'{i+1}\n{timestamp(start)} --> {timestamp(end)}\n{line}\n')
    return '\n'.join(cues)

async def synthesize(text):
    import edge_tts
    stream = edge_tts.Communicate(text,'ar-SA-HamedNeural',rate='-5%',boundary='WordBoundary')
    words = []
    with Path('voice.mp3').open('wb') as out:
        async for event in stream.stream():
            if event['type']=='audio':
                out.write(event['data'])
            elif event['type']=='WordBoundary':
                words.append(event)
    if len(words)<len(text.split())*.8:
        raise ValueError('Incomplete word timings')
    Path('voice.srt').write_text(subtitles(words),encoding='utf8')

def narrate(text):
    asyncio.run(asyncio.wait_for(synthesize(text),timeout=120))
