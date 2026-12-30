"""Render original Arabic vertical draft videos; no network or paid APIs."""
import json, subprocess, tempfile, wave, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT=Path("output");OUT.mkdir(exist_ok=True)
FONT="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
REG="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
def run(*args): subprocess.run(list(args),check=True,stdout=subprocess.DEVNULL)
def font(size,regular=False): return ImageFont.truetype(REG if regular else FONT,size)
def wrap(draw,text,f,maxwidth):
    lines=[];line=""
    for word in text.split():
        nxt=(line+" "+word).strip()
        if line and draw.textlength(nxt,font=f,direction="rtl")>maxwidth:
            lines.append(line);line=word
        else: line=nxt
    if line:lines.append(line)
    return lines
def frame(scene,category,source,i,n,path):
    im=Image.new("RGB",(720,1280));d=ImageDraw.Draw(im)
    for y in range(1280):
        t=y/1280;d.line((0,y,720,y),fill=(int(12+28*t),int(16+5*t),int(33+50*t)))
    for x in range(-1200,800,90):d.line((x,0,x+900,1280),fill=(34,35,61),width=1)
    d.text((50,100),"REAVEN MEDIA",font=font(27),fill="white")
    d.text((670,152),category,font=font(24),fill="#BCA8FF",anchor="ra",direction="rtl")
    d.line((50,200,670,200),fill="#5D468C",width=2)
    d.ellipse((250,255,470,475),outline="#9274ED",width=4)
    d.ellipse((230,235,490,495),outline="#4B3A79",width=2)
    d.text((360,365),f"{i+1:02d}",font=font(72),anchor="mm",fill="white")
    d.rounded_rectangle((42,540,678,940),radius=30,fill="#111523",outline="#63548C",width=2)
    for sz in range(48,23,-2):
        f=font(sz);lines=wrap(d,scene,f,550)
        if len(lines)*sz*1.75<320:break
    step=sz*1.75
    for j,line in enumerate(lines):
        d.text((360,735+(j-(len(lines)-1)/2)*step),line,font=f,anchor="mm",fill="white",direction="rtl")
    d.text((360,1000),"العالم في مقطع",font=font(28),anchor="mm",fill="#BCA8FF",direction="rtl")
    src=wrap(d,source,font(17,True),600)[:2]
    for j,line in enumerate(src):d.text((360,1055+j*28),line,font=font(17,True),anchor="mm",fill="#D0D3E0")
    for j in range(n):
        x=55+j*610/n;d.rounded_rectangle((x,1125,x+610/n-7,1133),4,fill="#BCA8FF" if j<=i else "#45435D")
    d.text((360,1170),"@reavenmedia",font=font(21),anchor="mm",fill="white")
    im.save(path)
def render(item):
    ident=item["id"]
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}",ident):raise ValueError("Bad id")
    scenes=item["scenes"]; narration=item["narration"]
    if len(scenes)!=len(narration) or not 1<=len(scenes)<=8:raise ValueError("Scene mismatch")
    if any(not isinstance(s,str) or not 1<=len(s)<=180 for s in scenes+narration):raise ValueError("Invalid scene")
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);parts=[]
        for i,(s,n) in enumerate(zip(scenes,narration)):
            png=tmp/f"{i}.png";wav=tmp/f"{i}.wav";mp4=tmp/f"{i}.mp4"
            frame(s,item["category"],item["source"],i,len(scenes),png)
            run("espeak-ng","-v","ar","-s","145","-w",str(wav),"--",n)
            with wave.open(str(wav)) as w:duration=max(3,w.getnframes()/w.getframerate()+0.4)
            if duration>25:raise ValueError("Narration too long")
            run("ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-framerate","24","-i",str(png),"-i",str(wav),"-vf","fade=t=in:st=0:d=0.18,format=yuv420p","-af","apad","-t",str(duration),"-c:v","libx264","-preset","fast","-crf","22","-c:a","aac","-ar","44100","-ac","1",str(mp4))
            parts.append("file '"+str(mp4)+"'")
        concat=tmp/"concat.txt";concat.write_text("\n".join(parts))
        run("ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(OUT/f"{ident}.mp4"))
    (OUT/f"{ident}.json").write_text(json.dumps(item,ensure_ascii=False,indent=2),encoding="utf-8")
if __name__=="__main__":
    import sys
    data=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else "automation/queue.json").read_text(encoding="utf-8"))
    for item in data["videos"][:3]:render(item)
