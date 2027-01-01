"""REAVEN end title, synced Arabic call to action and original two-note ident."""
import os, math, subprocess as sp, tempfile, wave
from pathlib import Path
import numpy as np
import imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
from captions import visual,fontpath
from narration import narrate

FF=imageio_ffmpeg.get_ffmpeg_exe()
LINE='إذا عجبتك القصة، لا تنسى اللايك والمتابعة. بكرة نلتقي بقصة جديدة!'
def seconds(path):
    return len(sp.check_output([FF,'-v','error','-i',str(path),'-ac','1','-ar','8000','-f','s16le','-']))/16000

def clamp(x):return max(0,min(1,x))
def ease(x):return 1-(1-clamp(x))**3
gold=(244,187,96)
ivory=(255,246,224)
def face(sz):return ImageFont.truetype(fontpath,sz,layout_engine=ImageFont.Layout.BASIC)
def card(root):
    length=seconds(root/'voice.mp3')+.15
    frames=math.ceil(length*24)
    y,x=np.ogrid[-1:1:1920j,-1:1:1080j]
    shade=np.exp(-2.35*(x*x+(y+.34)**2))
    bg=Image.fromarray(np.stack([a+b*shade for a,b in [(6,18),(12,27),(24,32)]],axis=-1).astype('uint8'))
    name,small,arab=face(88),face(31),face(63)
    lines=[visual(s) for s in ('إذا عجبتك القصة','لا تنسى اللايك والمتابعة','بكرة نلتقي بقصة جديدة')]
    stamps=[0,1.65,4.15]
    for cue in (root/'voice.srt').read_text(encoding='utf8').strip().split('\n\n'):
        p=cue.splitlines()
        if 'بكرة' in p[-1]:stamps[2]=float(p[1].split(' --> ')[0].split(':')[-1].replace(',','.'))
    enc=sp.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-threads','2','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',str(root/'end.mp4')],stdin=sp.PIPE)
    for frame in range(frames):
        t=frame/24
        im=bg.copy()
        d=ImageDraw.Draw(im)
        for i in range(58):
            px=(i*339.7+12*math.sin(t+i))%1080
            py=(i*147.3-t*(13+i%21))%1920
            r=1+i%3
            d.ellipse((px-r,py-r,px+r,py+r),(84+i%53,74+i%38,59))
        # Original angular bird. Its two folded wings open from the same hinge.
        spread=ease(t/.84)
        cy=602+54*(1-spread)+7*math.sin(t*2)
        for sign in (-1,1):
            for j,col in enumerate((gold,(212,143,61),(156,97,42))):
                pts=[(4,31+j*28),(96,1+j*40),(218-j*32,-138+j*74),(87,-60+j*50)]
                d.polygon([(540+sign*u*(.35+.65*spread),cy+v+(.93-spread)*u) for u,v in pts],col)
        d.polygon([(506,cy+23),(551,cy-43),(613,cy-36),(572,cy-12),(531,cy+154)],ivory)
        d.text((540,853+25*(1-ease((t-.18)/.63))),'R E A V E N',anchor='mm',font=name,fill=ivory)
        d.text((540,940),'M  E  D  I  A',anchor='mm',font=small,fill=gold)
        width=190*ease((t-.32)/.7)
        d.line((540-width,1040,540+width,1040),gold,3)
        for i,label in enumerate(lines):
            delta=t-stamps[i]
            if delta<0:continue
            fade=ease(delta/.31)
            col=gold if i==1 else ivory
            d.text((540,1168+i*108+19*(1-fade)),label,font=arab,anchor='mm',fill=tuple(int(v*fade) for v in col))
        if frame==42 or frame==frames-14:im.resize((360,640)).save(root/'card.jpg')
        enc.stdin.write(im.tobytes())
    enc.stdin.close()
    if enc.wait():raise RuntimeError('End title encoding failed')
    clock=np.arange(round(frames/24*44100))/44100
    tones=np.zeros_like(clock)
    for at,hz in ((.035,523.25),(.27,783.99)):
        u=np.maximum(0,clock-at)
        tones+=.045*np.sin(2*np.pi*hz*u)*np.exp(-3.1*u)*np.minimum(1,80*u)
    with wave.open(str(root/'ident.wav'),'wb') as wavefile:
        wavefile.setparams((1,2,44100,0,'NONE',''))
        wavefile.writeframes((tones*32767).astype('<i2').tobytes())
    return frames/24

def join(src,root,dest):
    end=card(root)
    length=seconds(src)
    speed=max(1,length/(44.6-end))
    if speed>1.23:raise ValueError('Narration too long to preserve natural pace')
    filters=(f'[0:v]setpts=(PTS-STARTPTS)/{speed},fps=24,setsar=1[v0];'
        f'[0:a]atempo={speed},aresample=44100,asetpts=PTS-STARTPTS[a0];'
        '[1:v]setsar=1,setpts=PTS-STARTPTS[v1];'
        '[2:a]loudnorm=I=-16:TP=-2:LRA=9,aresample=44100[spoken];'
        '[3:a][spoken]amix=inputs=2:duration=first:normalize=0[a1];'
        '[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]')
    sp.run([FF,'-y','-v','error','-i',str(src),'-i',str(root/'end.mp4'),'-i',str(root/'voice.mp3'),'-i',str(root/'ident.wav'),'-filter_complex',filters,'-map','[v]','-map','[a]','-threads','3','-preset','veryfast','-crf','18','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(dest)],check=True)
    if not 20<=seconds(dest)<=45:raise ValueError('Branded duration outside limits')

def append_outro():
    base=Path.cwd()
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        root=Path(tmp)
        try:
            os.chdir(root)
            narrate(LINE)
        finally:
            os.chdir(base)
        join(base/'draft.mp4',root,root/'complete.mp4')
        os.replace(root/'complete.mp4',base/'draft.mp4')
if __name__=='__main__':append_outro()
