import asyncio,subprocess,json
from pathlib import Path
import edge_tts,imageio_ffmpeg
from narration import subtitles
from world import episode
async def talk(day):
    sound=bytearray();words=[];marks=[]
    voices=[('ar-SA-HamedNeural','+9Hz'),('ar-SA-HamedNeural','+39Hz'),('ar-KW-FahedNeural','+12Hz'),('ar-SA-HamedNeural','-17Hz')]
    for who,line in episode(day)[1]:
        voice,pitch=voices[who]
        for attempt in range(3):
            try:
                data=bytearray();cues=[]
                async for e in edge_tts.Communicate(line,voice,pitch=pitch,rate='+6%',boundary='WordBoundary').stream():
                    if e['type']=='audio':data.extend(e['data'])
                    elif e['type']=='WordBoundary':cues.append(e)
                if len(cues)<len(line.split())*.7:raise ValueError('Voice incomplete')
                break
            except Exception:
                if attempt==2:raise
                voice='ar-SA-HamedNeural';await asyncio.sleep(2)
        pcm=subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-i','pipe:0','-ar','24000','-ac','1','-f','s16le','-'],input=data)
        offset=len(sound)/48000
        marks.append(offset)
        for w in cues:w['offset']+=round(offset*1e7)
        words.extend(cues)
        sound.extend(pcm);sound.extend(bytes(4800))
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','s16le','-ar','24000','-ac','1','-i','-','-b:a','160k','voice.mp3'],input=sound,check=True)
    Path('voice.srt').write_text(subtitles(words),encoding='utf8')
    Path('scenes.json').write_text(json.dumps(marks))
    print(day,len(sound)/48000)
if __name__=='__main__':asyncio.run(talk(1))
