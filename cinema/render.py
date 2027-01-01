import math,random,sys,re,os,subprocess as sp
from math import sin,cos,pi
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import bpy
from mathutils import Vector
import arabic_reshaper
from bidi.algorithm import get_display
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
def duration(path):
    return len(sp.check_output([ff,'-loglevel','error','-i',path,'-vn','-ac','1','-ar','8000','-f','s16le','-']))/16000
tempo=max(1.0,duration("voice.mp3")/44)
D=duration('voice.mp3')/tempo+.35
assert 20<=D<=45,D
fontpath='C:/Windows/Fonts/arialbd.ttf' if os.name=='nt' else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def clock(s):
    a,b,c=s.replace(',','.').split(':')
    return (3600*int(a)+60*int(b)+float(c))/tempo
subs=[]
for entry in Path('voice.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'):
    _,times,*lines=entry.splitlines()
    a,b=map(clock,times.split(' --> '))
    words=' '.join(lines).split()
    chunks=[]
    for w in words:
        if not chunks or len(chunks[-1])+len(w)>21 or chunks[-1].endswith('،'):chunks.append(w)
        else: chunks[-1]+=' '+w
    scale=(b-a)/sum(map(len,chunks))
    for line in chunks:
        subs.append((a,a+scale*len(line),get_display(arabic_reshaper.reshape(line))))
        a+=scale*len(line)
# Animated Blender ellipsoids, projected using a CPU impostor renderer
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8)
base=bpy.context.object
base.hide_render=True
objects={}
def ball(name,p,r,color):
    if name not in objects:
        ob=base.copy()
        ob.hide_render=False
        ob.name=name
        scene.collection.objects.link(ob)
        ob.color=tuple(x/255 for x in color)+(1,)
        objects[name]=ob
    ob=objects[name]
    ob.location=p
    ob.scale=r if isinstance(r,tuple) else (r,r,r)
    if frame%4==0:
        ob.keyframe_insert(data_path='location',frame=frame+1)
        ob.keyframe_insert(data_path='scale',frame=frame+1)
    points.append((tuple(ob.location),tuple(ob.scale),color))
def limb(name,a,b,r,color):
    n=19 if r<.04 else 8
    for j in range(n+1):
        ball(name+str(j),Vector(a).lerp(Vector(b),j/n),r,color)
F=24
N=round(D*F)
scene.frame_end=N
scene.render.fps=F
scene.camera=bpy.data.objects.new('Tracking',bpy.data.cameras.new('Lens'))
scene.collection.objects.link(scene.camera)
scene.camera.data.lens=42
scene.render.resolution_x,scene.render.resolution_y=1080,1920
W,H=540,960
y,x=np.mgrid[-1:1:128j,-1:1:128j].astype('f')
z=np.sqrt(np.maximum(0,1-x*x-y*y))
light=np.clip(.37+.55*z-.36*y-.22*x+.28*(1-z)**5,0,1.25)
mask=(z>0)*255
cache={}
def sphere(col):
    if col not in cache:
        rgb=light[:,:,None]*np.array(col)+np.maximum(0,x-y-.5)[:,:,None]*[48,29,18]
        cache[col]=Image.fromarray(np.dstack((rgb.clip(0,255),mask)).astype('uint8'))
    return cache[col]
def halo(size,col):
    a=np.exp(-size*(x*x+y*y))
    return Image.fromarray(np.dstack([a*0+c for c in col[:3]]+[a*col[3]]).astype('uint8'))
glow=halo(5,(255,159,41,128))
shadow=halo(5,(5,10,29,180))
sun=halo(3,(255,196,102,180))
def paste(im,s,X,Y,w,h):
    w,h=max(1,int(w)),max(1,int(h))
    q=s.resize((w,h),Image.Resampling.BILINEAR)
    im.paste(q,(int(X-w/2),int(Y-h/2)),q)
def mix(a,b,v):return tuple(round(i+(j-i)*v) for i,j in zip(a,b))
def clamp(t):return min(1,max(0,t))
stars=[(random.Random(i).randrange(W),random.Random(i+400).randrange(410)) for i in range(130)]
ink=(27,31,50)
cream=(244,219,176)
garden=Path('garden.flag').exists()
coat=(70,103,173) if garden else (39,131,143)
red=(224,68,36)
brand=ImageFont.truetype(fontpath,29)
# The subtitles already contain shaped glyphs in visual order. Do not run bidi twice.
from functools import lru_cache
@lru_cache(maxsize=128)
def caption_font(line):
    for size in range(76, 29, -2):
        face=ImageFont.truetype(fontpath,size,layout_engine=ImageFont.Layout.BASIC)
        left,_,right,_=face.getbbox(line,stroke_width=6)
        if right-left<=900:
            return face
    raise ValueError('Caption exceeds safe width')
def render(frame):
    points.clear()
    t=frame/F
    u=t/D
    rise=clamp((u-.49)*5)
    walk=1-clamp((u-.23)*30)+clamp((u-.39)*30)
    k=5.5*(t-D*min(.16,max(0,u-.23)))
    step=sin(k)*walk
    bob=.045*abs(step)+.012*sin(t*3)
    tilt=.06*sin(k*.5)+.13*(1-walk)
    # local +X is forward, Z up
    for i in (-1,1):
        s=str(i)
        foot=(.29*step*i,.135*i,.105+.16*max(0,i*cos(k))*walk)
        knee=(.1+foot[0]*.52,.135*i,.45+foot[2]*.36)
        limb('thigh'+s,(0,.135*i,.84+bob),knee,.113,ink)
        limb('shin'+s,knee,foot,.097,(51,64,82))
        ball('boot'+s,(foot[0]+.046,foot[1],foot[2]),(.185,.12,.106),(99,55,41))
        wrist=(.48+.038*step if i==-1 else -.32*step,.36*i,(1.12 if i==-1 else .87)+bob)
        elbow=(wrist[0]*.34-.06,.363*i,1.09+bob)
        limb('arm'+s,(0,.24*i,1.36+bob),elbow,.105,coat)
        limb('sleeve'+s,elbow,wrist,.096,coat)
        ball('hand'+s,wrist,.108,cream)
        if i==-1:hand=wrist
    ball('coat',(0,0,1.08+bob),(.286,.327,.475),coat)
    ball('pack',(-.285,0,1.13+bob),(.167,.272,.33),(143,74,45))
    ball('flap',(-.30,0,1.29+bob),(.18,.28,.19),(184,104,55))
    if garden:
        for side in (-1,1):
            for n,(dz,rad) in enumerate(((0,.18),(.108,.15),(.2,.083),(.24,.109))):
                ball('pot'+str(side)+'_'+str(n),(-.34,side*.288,1.02+bob+dz),(rad,rad,.21 if not n else .052),(205,105,57))
    for j in range(14):
        ball('scarf'+str(j),(-.17-j*.051,.03,1.44+bob+.074*sin(t*5-j*.45)-j*.01),(.096,.075,.077),red)
    ball('collar',(0,0,1.438+bob),(.33,.36,.135),red)
    h=1.827+bob
    ball('head',(0,0,h),(.416,.438,.425),cream)
    for i in (-1,1):
        ball('eye'+str(i),(.379,.161*i,h-.04-tilt),(.034,.034,.009 if t%3.3<.13 else .063),ink)
        ball('ear'+str(i),(-.03,.419*i,h-.07),.08,cream)
    ball('hair',(-.105,0,h+.14),(.416,.46,.37),ink)
    for j in range(13):
        a=j*.48
        ball('locks'+str(j),(.32*cos(a)-.03,.35*sin(a),h+.22+.046*cos(4*a)),(.145,.139,.18+.09*(1-cos(a))),ink)
    lx,ly,lz=hand
    lx+=.064*sin(k+.4)
    lz-=.32
    limb('chain',hand,(lx,ly,lz+.14),.018,ink)
    ball('fire',(lx,ly,lz),(.11,.11,.164),(255,231,127))
    for i in (-1,1):
        ball('cap'+str(i),(lx,ly,lz+.15*i),(.147,.147,.048),(112,64,29))
        limb('wire'+str(i),(lx+.10*i,ly-.047,lz-.14),(lx+.10*i,ly-.047,lz+.14),.012,ink)
    # camera cuts
    angle,dist,target,elev=[(-.78+t*.065,3.65,1.39,.04),(-2.36,6.4,1.05,.34),(-.33,3.37,1.5,.025),(-1.42,3.19,.62,.14),(-1.8+.49*sin(t*.53),5.32,1.13,.09),(-2.95,7.7,1.31,.23),(-.5-.7*(u-.7)*3,4.62,1.19,.04),(-1.54,5.4+(u-.9)*19,1.15,.14)][sum(u>v for v in (.14,.245,.385,.475,.612,.745,.903))]
    front=Vector((cos(angle)*cos(elev),sin(angle)*cos(elev),sin(elev)))
    right=Vector((-sin(angle),cos(angle),0))
    up=front.cross(right)
    cam=Vector((.105,0,target))+front*dist
    scene.camera.location=cam
    scene.camera.rotation_euler=(-front).to_track_quat('-Z','Y').to_euler()
    if frame%4==0:
        for prop in ('location','rotation_euler'):scene.camera.keyframe_insert(data_path=prop,frame=frame+1)
    def proj(p):
        v=Vector(p)-cam
        f=920/max(.01,-front.dot(v))
        return 270+right.dot(v)*f,480-up.dot(v)*f,f
    horizon=int(480-920*math.tan(elev))
    top=mix((7,15,41),(63,123,163),rise)
    low=mix((70,106,142),(255,205,140),rise)
    ground=mix((17,31,52),(139,96,75),rise)
    im=Image.new('RGB',(1,H))
    im.putdata([mix(top,low,clamp(j/max(1,horizon))) if j<horizon else mix(ground,ink,.48*(j-horizon)/(H-horizon)) for j in range(H)])
    im=im.resize((W,H),0)
    d=ImageDraw.Draw(im)
    for j,(X,Y) in enumerate(stars):
        if Y<horizon:
            d.point(((X+angle*90)%W,Y),mix((204,235,255),top,rise))
    X=358+26*sin(t*.24)
    Y=horizon-160+180*sin(pi*u)
    if rise:Y=horizon+30-186*rise
    paste(im,sun if rise else glow,X,Y,480,480)
    d.ellipse((X-48,Y-48,X+48,Y+48),fill=(255,245,205))
    for row in range(3):
        ridge=[(j,horizon-65+row*38+int(27*sin(j*.028+row+angle)+11*cos(j*.051+row)+6*sin(j*.12))) for j in range(-5,W+10,6)]
        d.polygon(ridge+[(W,horizon+60),(0,horizon+60)],mix(low,ground,.42+row*.21))
    road=mix((59,62,80),(202,144,90),rise)
    travel=(k/5.5)*1.03
    for i in range(-28,29):
        xx=i-travel%1
        pts=[proj((xx+a,b,0)) for a,b in ((0,-1),(1,-1),(1,1),(0,1))]
        if max(v[2] for v in pts)<2200:d.polygon([(v[0],v[1]) for v in pts],road)
    trees=[]
    for i in range(-20,21):
        for j in (-1,1):
            xx=i*1.7-travel%1.7
            X,Y,f=proj((xx,j*(2.6+.7*sin((i+int(travel/1.7))*47)),0))
            if f<920/dist*1.05 and -f<X<W+f and Y<880:trees.append((f,X,Y,i+int(travel/1.7)))
    for f,X,Y,i in sorted(trees):
        c=mix(low,mix((9,25,42),(50,72,66),rise),clamp(f/130))
        d.rectangle((X-.045*f,Y-f*1.4,X+.045*f,Y),c)
        for j in range(3):
            r=f*(.53-.08*j)
            B=Y-f*(.36+.48*j)
            d.polygon([(X-r,B),(X+r,B),(X,B-f*(1.46+.24*sin(i)))],c)
    for i in range(-20,21):
        X,Y,f=proj((i*.5-travel%.5,.83*sin((i+int(travel/.5))*13),0))
        if 0<f<470:d.ellipse((X-f*.038,Y-f*.011,X+f*.038,Y+f*.011),ground)
    if garden:
        for j in range(-45,46):
            X,Y,f=proj((j*.27-travel%.27,-.82+.09*sin(j+int(travel/.27)),0))
            if not (-30<X<W+30 and 0<Y<990 and f<500):continue
            h=f*(.09+.11*clamp((u-.46)*6))
            d.line((X,Y,X,Y-h),(75,137,81),max(1,int(f*.014)))
            rad=h*.124
            for petal in range(5):
                a=petal*pi*.4
                xx=X+rad*1.4*cos(a)
                yy=Y-h+rad*1.4*sin(a)
                d.ellipse((xx-rad,yy-rad,xx+rad,yy+rad),(255,157,137) if (j+int(travel/.27))%2 else (255,241,211))
            d.ellipse((X-rad,Y-h-rad,X+rad,Y-h+rad),(255,190,41))
    X,Y,f=proj((0,0,0))
    paste(im,shadow,X,Y,2*f,.43*f)
    X,Y,f=proj((lx,ly,0))
    paste(im,glow,X,Y,2*f,.5*f)
    im=im.resize((1080,1920),Image.Resampling.BILINEAR)
    d=ImageDraw.Draw(im)
    for (X,Y,f),r,c in sorted(((proj(p),r,c) for p,r,c in points),key=lambda v:v[0][2]):
        w=math.hypot(r[0]*right.x,r[1]*right.y)
        paste(im,sphere(c),2*X,2*Y,4*w*f,4*r[2]*f)
    X,Y,f=proj((lx,ly,lz))
    paste(im,glow,X*2,Y*2,2.92*f,2.92*f)
    for j in range(32):
        X=(j*137-27*t)%W
        Y=(j*313-17*t+17*sin(j+t))%H
        d.ellipse((2*X,2*Y,2*X+4,2*Y+4),(255,208,110))
    for a,b,line in subs:
        if a<=t<b:
            d.text((540,246),line,font=caption_font(line),anchor='mm',fill='white',stroke_width=6,stroke_fill=ink)
            d.rounded_rectangle((496,330,584,336),2,(255,188,76))
            break
    d.text((540,1752),'R E A V E N   /   M E D I A',anchor='mm',font=brand,fill='white',stroke_width=1,stroke_fill=ink)
    return im
points=[]
if '--check' in sys.argv:
    sheet=Image.new('RGB',(800,712))
    for i in range(8):
        frame=int((i+.5)*N/8)
        sheet.paste(render(frame).resize((200,356)),(200*(i%4),356*(i//4)))
    sheet.save('check.jpg')
else:
    proc=sp.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(F),'-i','-','-vf','format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','21','silent.mp4'],stdin=sp.PIPE)
    for frame in range(N):
        proc.stdin.write(render(frame).tobytes())
        if frame%100==0:print(frame,N,flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    sp.run([ff,'-loglevel','error','-y','-i','silent.mp4','-i','voice.mp3','-af',f'highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=44100,atempo={tempo},apad=pad_dur=0.5','-shortest','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','draft.mp4'],check=True)
    assert abs(duration('draft.mp4')-D)<.2
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('traveler.blend').resolve()))


