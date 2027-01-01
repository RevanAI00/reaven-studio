"""Deterministic environmental sound and gesture cues. No external samples."""
import subprocess
import numpy as np
import imageio_ffmpeg

def mix_track(duration,tempo,cut1,cut2,bridge_end,friend,race,space,brook_start,brook_end,gait=None):
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    rate=44100
    n=round(duration*rate)
    rng=np.random.default_rng(742)
    t=np.arange(n)/rate
    def noise(freq):
        size=int(duration*freq)+2
        return np.interp(t*freq,np.arange(size),rng.standard_normal(size))
    def window(a,b,ramp=.35):
        return np.clip((t-a)/ramp,0,1)*np.clip((b-t)/ramp,0,1)
    ambient=(noise(230)*.003+noise(720)*.0015)*(.84+.23*np.sin(2.3*t)+.17*np.sin(5*t))
    if not (space or race):
        ambient*=1-.91*window(cut1,cut2)
    def event(start,length,sound):
        i=int(start*rate)
        if i<0 or i>=n:return
        end=min(n,i+int(length*rate))
        x=np.arange(end-i)/rate
        ambient[i:end]+=sound(x)*np.minimum(1,x*220)*np.minimum(1,(length-x)*120)
    def water(a,b):
        if b<=a:return
        ambient[:]+=(noise(5100)*.003+noise(1400)*.004)*window(a,b)
        for at in np.arange(a+.21,b-.15,.124):
            pitch=rng.uniform(490,1380)
            event(at,.13,lambda x:.008*np.sin(6.283*x*(pitch+900*x))*np.exp(-33*x))
    if not race:water(bridge_end,cut1)
    if race:water(brook_start,brook_end)
    speed=9 if race else 5.5
    windows=gait or [(0,brook_start if race else cut1-.5,speed)]
    for at in [v for a,b,hz in windows for v in np.arange(np.pi/(2*hz),b,np.pi/hz) if v>=a]:
        if gait:
            event(at+.105,.10,lambda x:.013*np.exp(-35*x)*rng.normal(size=len(x)))
        timber=not race and at>bridge_end
        pitch=(162 if timber else 91)*rng.uniform(.88,1.12)
        event(at,.24,lambda x:np.exp(-24*x)*(.042*np.sin(6.283*(pitch-70*x)*x)+.014*rng.normal(size=len(x))))
        if timber:
            event(at,.22,lambda x:.016*np.sin(6.283*362*x)*np.exp(-17*x))
    if not (race or space):
        for at in (cut1+1,cut1+1.38):
            event(at,.38,lambda x:.01*np.sin(np.pi*x/.38)**2*rng.normal(size=len(x)))
    if friend and not race:
        event(cut2+2.53,.18,lambda x:.024*np.exp(-31*x)*rng.normal(size=len(x)))
    if gait:cut2=brook_start+1.6
    if not space:
        for at in (cut2+.35,cut2+.62,duration-2.1,duration-1.91):
            event(at,.16,lambda x:.009*np.sin(np.pi*x/.16)**2*np.sin(6.283*x*(2100+2300*x)))
    ambient*=window(0,duration,.25)
    pcm=np.asarray(ambient,dtype='<f4').tobytes()
    subprocess.run([ff,'-v','error','-y','-i','silent.mp4','-i','voice.mp3',
        '-f','f32le','-ar',str(rate),'-ac','1','-i','pipe:0','-filter_complex',
        f'[1:a]highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9,aresample=44100,atempo={tempo},apad=pad_dur=0.5[v];[v][2:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.94:level=false:latency=true[a]',
        '-map','0:v','-map','[a]','-shortest','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','draft.mp4'],input=pcm,check=True)
