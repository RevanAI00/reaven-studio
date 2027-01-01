import math,random,sys,re,os,subprocess as sp
from math import sin,cos,pi
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import bpy
from mathutils import Vector
from captions import visual, caption_font, fontpath
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
def duration(path):
    return len(sp.check_output([ff,'-loglevel','error','-i',path,'-vn','-ac','1','-ar','8000','-f','s16le','-']))/16000
tempo=max(1.0,duration("voice.mp3")/36.5)
D=duration('voice.mp3')/tempo+.35
assert 14<=D<=37,D
def clock(s):
    a,b,c=s.replace(',','.').split(':')
    return (3600*int(a)+60*int(b)+float(c))/tempo
subs=[]
cues=[]
for entry in Path('voice.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'):
    _,times,*lines=entry.splitlines()
    a,b=map(clock,times.split(' --> '))
    cues.append((a,b,re.sub('[\u064b-\u065f]','',' '.join(lines))))
    words=' '.join(lines).split()
    chunks=[]
    for w in words:
        if not chunks or len(chunks[-1])+len(w)>21 or chunks[-1].endswith('،'):chunks.append(w)
        else: chunks[-1]+=' '+w
    scale=(b-a)/sum(map(len,chunks))
    for line in chunks:
        subs.append((a,a+scale*len(line),visual(line)))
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
    if active_frame%4==0:
        ob.keyframe_insert(data_path='location',frame=active_frame+1)
        ob.keyframe_insert(data_path='scale',frame=active_frame+1)
    points.append((tuple(ob.location),tuple(ob.scale),color))
def limb(name,a,b,r,color):
    n=32 if name.startswith("tripod") else 16 if name=="trunk" else 19 if r<.04 else 8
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

story=' '.join(c[2] for c in cues)
space=any(w in story for w in ('القمر','الفوهات','القمري'))
race=any(w in story for w in ('السباق','سباق','ركض','عداء','الجري'))
friend=any(w in story for w in ('صديق','رفيق','زميل','أخوه')) and not space
def cue_after(ratio):
    return next((a for a,b,line in cues if a>=ratio*D),ratio*D)
cut1,cut2=cue_after(.21),cue_after(.63)
def smooth(v):
    v=clamp(v)
    return v*v*(3-2*v)
import hashlib
variant=hashlib.sha256(story.encode()).digest()[0]%4
coat,red=[((28,120,132),(204,63,38)),((60,78,139),(234,145,41)),((113,61,99),(240,157,61)),((45,111,87),(194,75,43))][variant]
if race:coat,red=(175,49,46),(248,193,52)
if space:coat,red=(62,73,129),(64,184,179)
voice=np.frombuffer(sp.check_output([ff,'-v','error','-i','voice.mp3','-ac','1','-ar','16000','-f','f32le','-']),dtype='<f4')
samples=round(16000*tempo/F)
power=np.sqrt(np.mean(np.pad(voice,(0,(-len(voice))%samples)).reshape(-1,samples)**2,axis=1))
power=np.convolve(power,[.18,.64,.18],mode='same')/max(.001,np.percentile(power,94))
raw=Path('review.txt').read_text(encoding='utf8').splitlines()[0] if Path('review.txt').exists() else story
question=raw.split('؟',1)[0] if '؟' in raw[:95] else ''
def clean(v):return re.sub('[^ء-ي]','',v)
def spoken_until():
    if not question:return 0
    length=0
    for a,b,line in cues:
        n=len(clean(line))
        if length+n>=len(clean(question)):
            return min(7.,a+(b-a)*(len(clean(question))-length)/max(1,n))
        length+=n
    return 0
talk_end=spoken_until()
mapping='خريطة الوادي' in story
timber='حزمة حطب' in story
summit='كان سالم يركض' in story and 'جدول' in story
def moment(word,fallback):
    for a,b,line in cues:
        if word in line:
            return a+(b-a)*line.index(word)/len(line)
    return fallback*D
fatigue=moment('ويعود',.18)
request=moment('ذات يوم',.345)
stroll=moment('الصغير',.435)
stream=moment('توقفا',.54)
dawn=moment('وشاهدا',.625)
arrive=moment('وصل سالم',.73)
delight=moment('ولأول',.82)

def companion(t,stage,x0,y0,size,direction,stride,cycle):
    child=stage>=2
    shade=(243,149,46) if child else (44,144,141)
    skin=(224,170,125)
    jump=.06*abs(stride*sin(cycle))+.015*sin(t*4)
    def pt(x,y,z):return (x0+direction*x*size,y0+y*size,z*size)
    def part(key,xyz,r,c):
        ball('kid'+key,pt(*xyz),tuple(q*size for q in r) if isinstance(r,tuple) else r*size,c)
    for side in (-1,1):
        j=str(side)
        foot=(.31*stride*sin(cycle)*side,.135*side,.11+.17*stride*max(0,side*cos(cycle)))
        knee=(.07+.50*foot[0],foot[1],.45+.33*foot[2])
        limb('kidleg'+j,pt(0,foot[1],.83+jump),pt(*knee),.115*size,ink)
        limb('kidshin'+j,pt(*knee),pt(*foot),.102*size,ink)
        part('shoe'+j,(foot[0]+.05,foot[1],foot[2]),(.19,.114,.106),(90,53,37))
        wave=stage in (2,7) and side==-1
        point=stage in (4,5) and side==-1
        end=(.12-.34*sin(cycle)*side*stride,.35*side,.92+jump+.2*stride)
        if wave:end=(.49,-.42,1.45+.18*sin(t*8))
        if stage==7 and side==-1:end=(.54,-.26,1.48+.062*sin(3*t))
        if point:end=(.68,-.29,1.14 if stage==4 else 1.64+.06*sin(t*3))
        elbow=(.26 if point or wave else end[0]*.45-.05,.36*side,1.16+jump)
        limb('kidarm'+j,pt(0,.24*side,1.36+jump),pt(*elbow),.108*size,shade)
        limb('kidwrist'+j,pt(*elbow),pt(*end),.093*size,shade)
        part('palm'+j,end,.11,skin)
    h=1.82+jump+.021*sin(t*4)
    part('jacket',(0,0,1.09+jump),(.29,.32,.47),shade)
    part('collar',(0,0,1.42+jump),(.32,.34,.11),(250,210,110))
    part('head',(0,0,h),(.409,.43,.415),skin)
    part('hair',(-.055,0,h+.158),(.395,.435,.218),(74,46,39))
    for i in (-1,1):
        part('eye'+str(i),(.38,.15*i,h-.05+(.07 if stage==5 else 0)),(.04,.036,.059 if t%3>.14 else .009),ink)
        part('ear'+str(i),(-.05,.41*i,h-.063),.078,skin)
    for n in range(9):
        v=n/4-1
        part('smile'+str(n),(.368+.01*v*v,.091*v,h-.19+.043*v*v),.016,(94,42,34))
    if child:
        part('cap',(-.066,0,h+.345),(.46,.46,.25),(52,117,170))
        part('visor',(.36,0,h+.22),(.24,.36,.045),(38,74,120))

def valley(t,stage):
    # Multi-plane mountain silhouettes move at different speeds.
    gold=smooth((t-dawn+.25)/2.15)
    night=stage<2
    top=(30,24,69) if night else mix((24,47,94),(48,135,178),gold)
    base=(249,133,78) if night else mix((238,149,123),(255,215,139),gold)
    im=Image.new('RGB',(1,H))
    im.putdata([mix(top,base,smooth(y/480)) for y in range(H)])
    im=im.resize((W,H),0)
    d=ImageDraw.Draw(im)
    for xx,yy in stars:
        if yy<310:d.point((xx,yy),mix((252,236,206),top,gold))
    sunx=270 if stage==5 else 417
    suny=295+9*t if night else 426-222*gold
    paste(im,sun,sunx,suny,480,480)
    rad=54 if stage==5 else 35
    d.ellipse((sunx-rad,suny-rad,sunx+rad,suny+rad),(255,246,197))
    motion=t*2.6 if stage==0 else (t-stroll)*1.12 if stage==3 else (t-arrive)*1.12 if stage==6 else 0
    for row in range(4):
        col=mix(base,(42,40,72) if night else (29,73,84),.30+row*.18)
        ridge=[]
        for xx in range(-4,550,4):
            j=xx+motion*(row+1)*4+row*165
            yy=328+row*53+51*sin(j*.014)+22*sin(.033*j)+4*sin(.24*j)
            ridge.append((xx,yy))
        d.polygon(ridge+[(W,H),(0,H)],col)
        if row in (0,1):
            for idx in range(8,len(ridge)-8):
                x1,y1=ridge[idx]
                if y1<ridge[idx-1][1] and y1<ridge[idx+1][1] and y1<298:
                    d.polygon([ridge[idx-3],(x1,y1-2),ridge[idx+3],(x1+4,y1+8),(x1,y1+4),(x1-4,y1+9)],(250,212,179))
    if stage<5:
        for n in range(13):
            x1=(73*n-52*motion)%780-110
            y1=555+21*sin(n*3)
            scale=50+23*sin(n*13)
            for j in range(3):
                r=scale*(1-.19*j)
                yy=y1-j*scale*.78
                d.polygon([(x1-r,yy),(x1,yy-2*r),(x1+r,yy)],(26,43,61) if night else (35,78,76))
    ground=(75,54,67) if night else (72,116,91) if stage in (3,4,5) else (147,100,79)
    d.rectangle((0,540,W,H),ground)
    if stage not in (4,5):
        d.polygon([(0,612),(540,565),(540,713),(0,828)],mix(ground,(240,182,119),.39))
    for n in range(85):
        y1=552+(57*n)%412
        x1=(83*n+97*sin(n*24.77)-motion*(y1-443)*.64)%579-18
        r=2+n%6
        d.ellipse((x1-r,y1-r*.28,x1+r,y1+r*.28),mix(ground,ink,.24))
        if stage in (3,4,5,7) and y1>740:
            d.line((x1,y1,x1+3,y1-22),(42,85,67),3)
            d.ellipse((x1-r,y1-24-r,x1+r,y1-24+r),(255,195,80) if n%2 else (251,232,203))
    if stage in (4,5):
        for y1 in range(548,960,2):
            width=10+(y1-548)*.64
            mid=294+112*sin(y1*.018)
            mid+=215 if stage==4 else 249
            d.line((mid-width,y1,mid+width,y1),mix((112,188,192),(31,100,140),(y1-548)/412),2)
            rx=mid+.7*width*sin(y1*5+t*3)
            if y1%6==0:d.line((rx,y1,rx+18,y1),(255,221,139) if stage==5 else (178,226,230),2)
    if stage>=6:
        xx=449+max(0,delight-t)*57
        d.line((xx,253,xx,592),ink,6)
        d.polygon([(xx,256),(xx-106,269+10*sin(5*t)),(xx-82,296),(xx-111,331+7*sin(t*5)),(xx,324)],(194,49,40))
        for n in range(4):
            r=45-7*n
            d.ellipse((xx-r,577-n*13,xx+r,599-n*13),(95+12*n,74+9*n,66+6*n))
    return im

from optics import Director
director=Director(cues,story,D,os.environ.get('GITHUB_RUN_ID','local'))
print('Selected shots:',[(round(a,2),i+1) for a,b,i in director.plan],flush=True)

def render(frame):
    global active_frame
    active_frame=frame
    points.clear()
    t=frame/F
    insert=director.insert(t)
    if insert is not None:
        return captioned(insert,t)
    u=t/D
    act=int(t>=cut1)+int(t>=cut2)
    def when(keys, fallback):
        return next((a for a,b,line in cues if any(word in line for word in keys)),fallback)
    bridge=cue_after(.10)<=t<cut1
    late=t>=cue_after(.44)
    finale=t>=cue_after(.80)
    brook=race and when(('جدول','توقفا'),cut2)<=t<when(('وصل سالم','متأخرا'),cue_after(.79))
    together=race and friend and t>=when(('أخوه','أخيه'),cut2)
    meet=friend and (together if race else act==2)
    tree_demo=space and 'شجرة' in story and t>=when(('تخيل','شجرة'),cut2)
    phrase=next((line for a,b,line in cues if a<=t<b),'')
    rise=0 if space else (.1,.55,1)[act]
    running=race and not together and t<cut2
    walk=(1-smooth((t-cut1+1.0))) if not running else 1-smooth(t-cut2+1)
    if together and not brook and not finale:walk=.8
    k=(9 if running else 5.5)*t
    if timber:
        walk=.55 if t<moment('فسقطت',.18) else 0
        meet=False
        running=False
    if summit:
        stage=sum(t>=stamp for stamp in (fatigue,request,stroll,stream,dawn,arrive,delight))
        meet=False
        running=stage==0
        walk={0:1,3:.81,6:.9}.get(stage,0)
        k=(9 if running else 5.6)*t
    step=sin(k)*walk
    bob=(.09 if running else .045)*abs(step)+.012*sin(t*3)
    react=max((smooth((t-a+.35)/.5)*smooth((b+.55-t)/.6) for a,b,line in cues
               if any(w in line for w in ('فكر','تذكر','يلوم','العتاب','قلب','سالم','تأمل','ندم','خاف','المغفرة'))),default=0)
    look=space and not tree_demo and (act or 'القمر' in phrase)
    tilt=.03*sin(t*2)+.072*react-(.096 if look else 0)
    gesture=smooth((t-cut1)/.7) if act==1 else smooth((t-cut2)/.75)
    reach=smooth((t-cut2-1.3)/1.5) if meet else 0
    speaking=t<talk_end and frame<len(power)
    jaw=clamp((power[frame]-.08)*1.18) if speaking else 0
    cheer=reach if meet else smooth((u-.73)*6)
    worry=max(react,1.0 if any(x in phrase for x in ('الإساءة','خصومة','حزن','خطئهم','متعب')) else 0)
    surprise=1.0 if look or (speaking and t<1.15) else 0.
    reading=act==1 and not(space or race) and not late
    if mapping or timber:reading=False
    if mapping:tilt=.067
    if reading:tilt=.047+.016*sin(t*3)
    if summit:
        tilt={1:.077,2:.07,4:.064,5:-.08,7:-.045}.get(stage,0)
        cheer=float(stage>=6)
        worry=float(stage==1)
        if stage==1:jaw=.33+.19*sin(t*6)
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
        if act and not running and i==-1:
            if meet:
                aim=(.62,-.16,1.15+.04*sin(t*5))
                amount=reach
            elif look:
                aim=(.48,-.4,1.78+.04*sin(t*2))
                amount=gesture
            else:
                aim=(.60-.29*react,-.30+.20*react,1.22+.1*react+.07*sin(2*t))
                amount=gesture
            wrist=tuple(Vector(wrist).lerp(Vector(aim),amount))
            elbow=(.21,-.43,1.04+.29*int(bool(look))*amount+bob)
        if running:
            wrist=(.22+.34*step*i,.36*i,1.22+.23*step*i+bob)
            elbow=(-.16+.24*step*i,.37*i,1.04+bob)
        if reading:
            wrist=(.49,.24*i,1.15+bob+.032*sin(3*t))
            elbow=(.16,.37*i,1.01+bob)
        if summit and not running:
            wrist=(.06-.33*step*i,.36*i,.91+bob)
            if stage==1:wrist=(.33,.31*i,.78+.033*sin(5*t))
            if stage==2 and i==-1:wrist=(.56,-.32,1.17+.1*sin(t*4))
            if stage==4 and i==-1:wrist=(.51,-.28,1.02+.07*sin(3*t))
            if stage==7 and i==-1:wrist=(.56,-.16,1.10+.05*sin(3*t))
            elbow=(wrist[0]*.4-.04,.385*i,1.09+bob)
        if timber:
            wrist=(.46,.30*i,1.07+bob-.18*smooth((t-moment('فسقطت',.18))/.4))
            elbow=(.13,.38*i,1.0+bob)
        if mapping and not meet:
            wrist=(.49,.29*i,1.12+bob)
            elbow=(.13,.37*i,1.03+bob)
        limb('arm'+s,(0,.24*i,1.36+bob),elbow,.105,coat)
        limb('sleeve'+s,elbow,wrist,.096,coat)
        ball('hand'+s,wrist,(.132,.088,.074) if act and i==-1 else .108,cream)
        if act and i==-1:
            ball('thumb',(wrist[0]-.01,wrist[1]-.053,wrist[2]+.062),.048,cream)
        if i==-1:hand=wrist
    ball('coat',(0,0,1.08+bob),(.286,.327,.475),coat)
    if reading:
        # Two hinged page blocks lifted by the wrists.
        for side in (-1,1):
            for n in range(9):
                v=n/8
                for j in range(5):
                    ball(f'book{side}/{n}/{j}',(.37+.058*j,side*(.025+.196*v),hand[2]+.054+.07*v+.019*j),(.055,.027,.021),(250,222,164) if j<4 else (113,51,36))
        flip=pi*smooth((t-cut1-.45)/1.5)
        for n in range(10):
            r=.022*n
            ball('page'+str(n),(.48,r*cos(flip),hand[2]+.13+r*sin(flip)),(.107,.023,.018),(255,244,208))
    for j in range(3):
        ball('button'+str(j),(.286,0,1.25-.128*j+bob),.025,(242,183,77))
    if race or variant==1:
        limb('trim',(.27,-.1,1.29+bob),(.27,-.11,.94+bob),.019,red)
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
        ball('eye'+str(i),(.391,.161*i,h-.04-tilt),(.034,.034,.009 if t%3.3<.13 else .061+.014*surprise-.014*cheer),ink)
        ball('ear'+str(i),(-.03,.419*i,h-.07),.08,cream)
    # Face curves are placed on the head surface so profile shots occlude them.
    def facepoint(y0,z0):
        return (.417*math.sqrt(max(.01,1-(y0/.438)**2-(z0/.425)**2)),y0,h+z0)
    mouth_z=-.201-.38*tilt
    for side in (-1,1):
        for j in range(7):
            v=j/6
            zz=.057-.64*tilt+.024*sin(v*pi)+.043*surprise+.036*worry*(1-v)-.019*cheer
            ball(f'brow{side}/{j}',facepoint(side*(.095+.123*v),zz),.014,(67,40,37))
    for j in range(13):
        v=j/6-1
        zz=mouth_z+(.045*cheer-.024*worry+.014)*v*v
        ball('lip'+str(j),facepoint(v*(.089+.022*cheer-.027*surprise),zz),(.018,.015,.009+.052*jaw*math.sqrt(max(0,1-v*v))),(74,32,37))
    if jaw>.45:
        px,py,pz=facepoint(0,mouth_z-.021)
        ball('tongue',(px+.014,py,pz),(.012,.041,.013*jaw),(212,100,93))
    ball('hair',(-.105,0,h+.14),(.416,.46,.37),ink)
    for j in range(13):
        a=j*.48
        ball('locks'+str(j),(.32*cos(a)-.03,.35*sin(a),h+.22+.046*cos(4*a)+.104*max(0,cos(a))),(.145,.139,.18+.09*(1-cos(a))),ink)
    if meet:
        # A contemporary friend faces Salem across the terrace.
        other_start=len(points)
        Xf=1.43
        hf=1.78+.025*sin(t*3+.5)
        green=(201,115,43) if together else [(48,106,109),(58,111,94),(97,76,130),(38,102,133)][variant]
        for side in (-1,1):
            sy=.14*side
            limb('otherLeg'+str(side),(Xf,sy,.84),(Xf,sy,.12),.108,ink)
            ball('otherBoot'+str(side),(Xf-.05,sy,.1),(.18,.12,.103),(86,46,32))
            end=(Xf-.12,side*.36,.87)
            if side==-1:
                end=tuple(Vector(end).lerp(Vector((.77,-.16,hand[2])),reach))
            elbow=(Xf-.24,side*.38,1.04)
            limb('otherArm'+str(side),(Xf,side*.25,1.36),elbow,.105,green)
            limb('otherSleeve'+str(side),elbow,end,.092,green)
            ball('otherHand'+str(side),end,.109,(214,159,113))
            ball('otherEye'+str(side),(Xf-.38,.15*side,hf-.055),(.033,.03,.055),ink)
        ball('otherBody',(Xf,0,1.07),(.30,.33,.47),green)
        ball('otherHead',(Xf,0,hf),(.413,.424,.416),(214,159,113))
        for j in range(11):
            v=j/5-1
            ball('otherSmile'+str(j),(Xf-.368-.013*reach,.085*v,hf-.196+(.016+.038*reach)*v*v),.015,(83,44,38))
        ball('otherHair',(Xf+.065,0,hf+.227),(.45,.45,.279),(65,42,47))
        for j in range(7):
            ball('otherCurl'+str(j),(Xf-.29,.104*(j-3),hf+.22+.05*sin(j)),.12,(65,42,47))
        ball('otherCollar',(Xf,0,1.411),(.32,.34,.12),(245,177,69))
        if together:
            ball('childCap',(Xf,0,hf+.33),(.465,.445,.227),(44,104,153))
            ball('childVisor',(Xf-.36,0,hf+.221),(.241,.361,.042),(34,68,110))
            adjusted=[]
            for pos,rad,color in points[other_start:]:
                px,py,pz=pos
                adjusted.append(((1.22+.76*(px-1.43),py*.76,pz*.76),tuple(r*.76 for r in rad),color))
            points[other_start:]=adjusted
    if timber:
        for j in range(6):
            fall=clamp((t-moment('فسقطت',.18)-j*.089)/.52)
            each=t-moment('عودين',.36)-(j//2)*3.0
            pickup=smooth(each/.72) if j<4 else 0
            zlog=(1.18+bob+.122*(j//2))*(1-fall**2)+.085*fall**2
            zlog+=.064*abs(sin(10*max(0,t-moment('فسقطت',.18)-j*.089-.52)))*math.exp(-6*max(0,t-moment('فسقطت',.18)-j*.089-.52))
            xlog=.4+.135*(j%2)+fall*(.13+j*.105)
            xlog+=(1.1+max(0,each-.75)*1.7-xlog)*pickup
            zlog+=pickup*(.64+.11*(j%2))
            if xlog<2.7:
                p=(xlog,-.48,zlog)
                limb('log'+str(j),p,(xlog,.46,zlog),.074,(124,66,38))
                ball('ring'+str(j),p,(.066,.022,.066),(231,178,104))
        if t>=moment('طفل',.30):
            delay=t-moment('عودين',.36)
            offset=max(0,delay%3-.75)*1.7 if 0<delay<6 else 0
            companion(t,3,1.41+offset,.12,.72,1 if offset else -1,.8 if offset else 0,t*7)
    if mapping and meet:
        for n in range(10):
            ball("scroll"+str(n),(.44+.39*reach,-.19,hand[2]+.03*n),.059,(255,223,156))
    if mapping and not meet:
        for n in range(15):
            ball('paper'+str(n),(.51,(n-7)*.04,1.22+bob+.045*cos(n*.42)),(.22,.04,.018),(242,203,142))
    if summit:
        # Lean into the sprint, then catch breath. Rotate the torso about the hips.
        bend={0:.14,1:.39+.048*sin(t*5),2:.09,4:.21}.get(stage,0)
        for idx,(pos,r,c) in enumerate(points):
            xp,yp,zp=pos
            if zp>.81:
                points[idx]=((xp*cos(bend)+(zp-.81)*sin(bend),yp,.81+(zp-.81)*cos(bend)-xp*sin(bend)),r,c)
        childx=1.18
        childy=.08
        if stage==0:
            childx=1.22-2.5*smooth(t/fatigue)
            childy=.91
            companion(t,stage,childx,childy,.98,1,1,t*8.65+1)
        elif stage>=2:
            childx=1.13 if stage!=5 else 0
            childy=.35 if stage==3 else -1.12 if stage==5 else .03
            companion(t,stage,childx,childy,.74,-1 if stage in (2,7) else 1,walk,t*7.2)
    lx,ly,lz=hand
    lx+=.064*sin(k+.4)
    lz-=.32
    hide_lamp=running or summit or mapping or timber
    if hide_lamp or act:
        lx,ly,lz=(-.56,-.24,.22)
    else:
        limb('chain',hand,(lx,ly,lz+.14),.018,ink)
    if not hide_lamp:
        ball('fire',(lx,ly,lz),(.11,.11,.164),(255,231,127))
    for i in (() if hide_lamp else (-1,1)):
        ball('cap'+str(i),(lx,ly,lz+.15*i),(.147,.147,.048),(112,64,29))
        limb('wire'+str(i),(lx+.10*i,ly-.047,lz-.14),(lx+.10*i,ly-.047,lz+.14),.012,ink)
    # camera cuts
    angle,dist,target,elev=[(-.78+t*.065,3.65,1.39,.04),(-2.36,6.4,1.05,.34),(-.33,3.37,1.5,.025),(-1.42,3.19,.62,.14),(-1.8+.49*sin(t*.53),5.32,1.13,.09),(-2.95,7.7,1.31,.23),(-.5-.7*(u-.7)*3,4.62,1.19,.04),(-1.54,5.4+(u-.9)*19,1.15,.14)][sum(u>v for v in (.14,.245,.385,.475,.612,.745,.903))]
    if speaking:
        angle,dist,target,elev=(-.36-.14*sin(t),3.75-.15*sin(t),1.43,.008)
    if act==1:
        angle,dist,target,elev=(-1.35+.34*sin(t*.65),4.95-.83*gesture,1.30,.055)
    if act==2:
        angle,dist,target,elev=(-1.57+.15*sin(t*.59),6.55 if meet else 5.45,1.12,.075)
    if space and act==1:dist=5.45
    if act==1 and late and not space and not running:
        angle,dist,target,elev=(-.68+.09*sin(t),3.92,1.38,.06)
    if meet and finale:dist=5.6 if not race else 7.75
    if meet and not race:angle=-1.17+.09*sin(t*.7)
    if together:angle=-1.56+.12*sin(t)
    if tree_demo:angle,dist,target,elev=(-1.6+.61*sin(t*1.3),6.5,1.1,.17)
    if together:dist=7.1 if brook else 6.55
    if timber:
        angle,dist,target,elev=(-1.32,6.75,1.11,.14)
    if summit:
        angle,dist,target,elev,center=[
            (-1.37+.13*sin(t),7.0-.53*sin(t),1.12,.09,.02),
            (-.61,4.02,1.15,.12,.33),
            (-1.43,5.71,1.1,.07,.57),
            (-1.13,6.3,1.12,.09,.57),
            (-1.56,7.55,1.01,.28,.74),
            (-pi+.10,7.3+.28*(t-dawn),1.48,.03,0),
            (-1.47,7.84,1.15,.11,.61),
            (-1.22-.13*sin(t),6.05+.26*(t-delight),1.18,.09,.53)
        ][stage]
    front=Vector((cos(angle)*cos(elev),sin(angle)*cos(elev),sin(elev)))
    right=Vector((-sin(angle),cos(angle),0))
    up=front.cross(right)
    cam=Vector((center if summit else .70 if timber or meet or tree_demo else .105,-.56 if summit and stage==5 else 0,target))+front*dist
    scene.camera.location=cam
    scene.camera.rotation_euler=(-front).to_track_quat('-Z','Y').to_euler()
    if frame%4==0:
        for prop in ('location','rotation_euler'):scene.camera.keyframe_insert(data_path=prop,frame=active_frame+1)
    def proj(p):
        v=Vector(p)-cam
        f=920/max(.01,-front.dot(v))
        return 270+right.dot(v)*f,480-up.dot(v)*f,f
    if timber:
        im=valley(10.,3)
        sx,sy,sf=proj((1.41,0,0))
        if t>=moment('طفل',.30):paste(im,shadow,sx,sy,sf,.32*sf)
    elif summit:
        im=valley(t,stage)
        if stage!=1:
            sx,sy,sf=proj((childx,childy,0))
            paste(im,shadow,sx,sy,1.43*sf,.35*sf)
    else:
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
        if act: Y=-600
        paste(im,sun if rise else glow,X,Y,480,480)
        d.ellipse((X-48,Y-48,X+48,Y+48),fill=(255,245,205))
        for row in range(3):
            ridge=[(j,horizon-65+row*38+int(27*sin(j*.028+row+angle)+11*cos(j*.051+row)+6*sin(j*.12))) for j in range(-5,W+10,6)]
            d.polygon(ridge+[(W,horizon+60),(0,horizon+60)],mix(low,ground,.42+row*.21))
        road=mix((59,62,80),(202,144,90),rise)
        travel=(k/5.5)*1.03 if not act or running else 0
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
        if bridge and not running:
            # Planked bridge above water, split by the vanishing point.
            d.rectangle((0,horizon,W,H),(38,72,93))
            for j in range(85):
                xx=(j*163+12*t)%W
                yy=horizon+(j*113)%(H-horizon)
                d.line((xx,yy,xx+21,yy),(64,108,122),2)
            for j in range(16):
                v=(j+t*2)%16
                def edge(vv,side):
                    return (270+side*(30+1.9*vv*vv),horizon+vv*vv*2.8)
                d.polygon([edge(v,-1),edge(v,1),edge(v+.95,1),edge(v+.95,-1)],(107+int(v)%2*6,72,53))
            for side in (-1,1):
                for j in range(2,15,2):
                    xx,yy=edge(j,side)
                    d.line((xx,yy,xx,yy-j*10),(58,39,34),max(2,j))
                d.line([ (edge(j,side)[0],edge(j,side)[1]-j*10) for j in range(16)],(186,134,72),5)
        if act or running:
            # New sets: reading room, track, observatory and rooftop.
            d.rectangle((0,horizon,W,H),mix((38,44,69),(202,155,119),rise))
            for j in range(1,13):
                yy=horizon+j*j*5
                d.line((0,yy,W,yy),mix((58,62,91),(172,118,91),rise),2)
            for j in range(-6,7):
                d.line((270,horizon,270+j*200,H),mix((58,62,91),(172,118,91),rise),2)
            if act==1 and not space and not running and not together:
                d.rectangle((0,0,W,horizon+110),(63,43,55))
                for j in range(7):
                    yb=horizon+80-j*78
                    for n in range(34):
                        left=16*n+3
                        color=[(99,47,47),(147,85,55),(45,83,86),(162,115,66),(57,60,87)][(j+n*n)%5]
                        d.rectangle((left,yb-49-12*sin(j+n),left+13,yb),color)
                        d.line((left,yb-10,left+12,yb-10),(190,145,84),2)
                    d.rectangle((0,yb,W,yb+9),(95,60,42))
                for pad,color in [(0,(186,125,75)),(10,(60,41,48)),(19,(243,182,104))]:
                    d.rounded_rectangle((120+pad,95+pad,420-pad,horizon+101),145-pad,color)
                for xx in (210,270,330):
                    d.line((xx,140,xx,horizon+100),(114,72,55),6)
                paste(im,sun,270,296,500,500)
                if late:
                    # A quiet courtyard with carved arches and brass lights.
                    d.rectangle((0,0,W,horizon+90),(85,66,79))
                    for j in range(3):
                        l=j*192-12
                        d.rounded_rectangle((l,88,l+178,horizon+120),89,(222,156,105),outline=(245,197,128),width=8)
                        d.rectangle((l+8,240,l+170,horizon+81),(204,128,83))
                        xx=l+89+7*sin(t+j)
                        d.line((l+89,93,xx,192),ink,3)
                        d.polygon([(xx,180),(xx-16,195),(xx-13,227),(xx,240),(xx+13,227),(xx+16,195)],(255,222,127))
                        paste(im,glow,xx,208,134,134)
                    d.rectangle((0,horizon+51,W,horizon+95),(108,65,57))
            elif running:
                d.rectangle((0,horizon-16,W,horizon+53),(69,113,88))
                d.rectangle((0,horizon+53,W,H),(174,82,61))
                for j in range(5):
                    d.line((0,horizon+75+j*j*31,W,horizon+75+j*j*31),(247,220,174),4)
                for j in range(6):
                    xx=(j*114-t*170)%684-65
                    d.line((xx,horizon+56,xx-48,H),(222,144,99),3)
            else:
                for j in range(15):
                    xx=42*j-35+12*sin(angle)
                    yy=horizon-65-int(38*sin(j*41))
                    d.rectangle((xx,yy,xx+40,horizon+30),mix((25,34,64),(158,91,69),rise))
                    for n in range(3):
                        d.rectangle((xx+8,yy+10+n*19,xx+15,yy+20+n*19),(255,205,126))
                d.rectangle((0,horizon+25,W,horizon+102),mix((35,43,69),(175,105,74),rise))
                d.rectangle((0,horizon+19,W,horizon+29),mix((80,89,125),(233,175,112),rise))
                if tree_demo:
                    d.rectangle((0,horizon-116,W,H),(49,94,84))
                    for j in range(12):
                        a=j*pi/6+t
                        d.ellipse((257+177*cos(a),600+42*sin(a),264+177*cos(a),607+42*sin(a)),(217,200,123))
                    limb('trunk',(1.53,0,.01),(1.53,0,1.77),.14,(105,72,44))
                    for j in range(7):
                        ball('leaves'+str(j),(1.53+.4*cos(j),.26*sin(j),1.91+.28*sin(j)),.48,(58,135,86))
                elif space:
                    d.rectangle((0,0,W,horizon-109),(12,24,56))
                    for xx,yy in stars:
                        if yy<horizon-110:d.ellipse((xx,yy,xx+2,yy+2),(174,206,255))
                    mx,my=408,223
                    paste(im,glow,mx,my,320,320)
                    d.ellipse((mx-66,my-66,mx+66,my+66),(252,238,200))
                    for j in range(10):
                        xx=mx+41*sin(17*j)
                        yy=my+35*cos(31*j)
                        d.ellipse((xx-6,yy-6,xx+6,yy+6),(228,212,175))
                    if act==1:
                        for j in (-1,1):
                            limb('tripod'+str(j),(.73,-.15,1.97),(.73+j*.31,-.15,.04),.059,ink)
                        limb('scope',(.43,-.15,1.81),(1.12,-.15,2.19),.105,(166,108,49))
                        ball('lens',(1.12,-.15,2.19),.14,(52,88,119))
                else:
                    paste(im,sun,399,246,370,370)
                    d.ellipse((361,208,437,284),(255,240,178))
            if together:
                for row in range(horizon+146):
                    d.line((0,row,W,row),mix((49,94,142),(250,187,119),clamp(row/horizon)))
                d.ellipse((347,horizon-122,439,horizon-30),(255,244,177))
                for j in range(3):
                    ridge=[(xx,horizon-25+j*47+int(46*sin(xx*.018+j*8)+14*sin(xx*.038))) for xx in range(-5,550,5)]
                    d.polygon(ridge+[(W,horizon+160),(0,horizon+160)],[(184,125,96),(131,91,84),(67,91,77)][j])
                if brook:
                    d.rectangle((0,horizon+148,W,H),(74,116,88))
                    for yy in range(horizon+150,H,3):
                        xx=243+86*sin(yy*.015)
                        width=42+(yy-horizon-148)*.38
                        d.line((xx-width,yy,xx+width,yy),(58,144,170),4)
                        if yy%5==0:
                            xx+=.65*width*sin(yy*8+t*3)
                            d.line((xx,yy,xx+16,yy),(177,227,214),2)
            if meet:
                sx,sy,sf=proj((1.43,0,0))
                paste(im,shadow,sx,sy,1.7*sf,.42*sf)
    X,Y,f=proj((0,0,0))
    paste(im,shadow,X,Y,2*f,.43*f)
    X,Y,f=proj((lx,ly,0))
    if not hide_lamp:paste(im,glow,X,Y,2*f,.5*f)
    im=director.background(im,dist).resize((1080,1920),Image.Resampling.BILINEAR)
    d=ImageDraw.Draw(im)
    for (X,Y,f),r,c in sorted(((proj(p),r,c) for p,r,c in points),key=lambda v:v[0][2]):
        w=math.hypot(r[0]*right.x,r[1]*right.y)
        paste(im,sphere(c),2*X,2*Y,4*w*f,4*r[2]*f)
    X,Y,f=proj((lx,ly,lz))
    if not hide_lamp:paste(im,glow,X*2,Y*2,2.92*f,2.92*f)
    for j in range(32):
        X=(j*137-27*t)%W
        Y=(j*313-17*t+17*sin(j+t))%H
        d.ellipse((2*X,2*Y,2*X+4,2*Y+4),(255,208,110))
    if mapping and moment('رسم',.08)<t<moment('أعطى',.64):
        # Overhead insert of Salem's route. The first draft tears at the mistake.
        d.rectangle((0,0,1080,1920),(80,48,39))
        for j in range(26):
            d.line((0,j*78,1080,j*78),(57,37,34),4)
        torn=moment('مزق',.16)
        reset=moment('ذات مساء',.32)
        split=smooth((t-torn)/.9)*(1-smooth((t-reset+.45)/.45))
        for side in [-1,1]:
            edge=[(540+side*split*214+17*sin(n*71),410+28*n) for n in range(40)]
            d.polygon(edge+[(540+side*(452+split*214),1502),(540+side*(452+split*214),410)],(245,214,159))
        if split>=.04:
            d.line([(210-214*split,1260),(402-214*split,1120),(283-214*split,990),(530-214*split,963)],(44,103,103),11)
        if split<.04:
            route=[(219,1340),(381,1181),(267,1023),(621,956),(748,775),(554,650),(795,524)]
            f=clamp((t-reset)/max(1,moment('وصل',.58)-reset)) if t>=reset else .54*clamp((t-moment('رسم',.08))/max(.2,torn-moment('رسم',.08)))
            for j in range(12):
                xx,yy=169+(j*283)%696,502+(j*133)%837
                d.polygon([(xx-38,yy),(xx,yy-55),(xx+44,yy)],(193,151,94))
            for j,(xx,yy) in enumerate(route[:-1]):
                amount=clamp(6*f-j)
                px=xx+(route[j+1][0]-xx)*amount
                py=yy+(route[j+1][1]-yy)*amount
                d.line((xx,yy,px,py),(44,103,103),11)
                if t>=reset and j in (1,3,5):
                    for sign in (-1,1):d.line((xx-17,yy-17*sign,xx+17,yy+17*sign),(180,54,34),9)
                if amount<1:break
            d.line((px,py,px+177,py+304),(154,77,38),31)
            d.ellipse((px+36,py+89,px+219,py+291),cream)
            d.line((px+133,py+247,px+370,py+610),coat,139)
    return captioned(im,t)

def captioned(im,t):
    im=director.finish(im)
    d=ImageDraw.Draw(im)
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
    from foley import mix_track
    marked=lambda keys,fallback:next((a for a,b,line in cues if any(word in line for word in keys)),fallback)
    mix_track(D,tempo,cut1,cut2,cue_after(.10),friend,race,space,
              marked(('جدول','توقفا'),cut2) if 'جدول' in story else cut2,
              marked(('وصل سالم','متأخرا'),cue_after(.79)) if 'جدول' in story else cut2,
              gait=[(0,fatigue,9),(stroll,stream,5.6),(arrive,delight,5.6)] if summit else None)
    assert abs(duration('draft.mp4')-D)<.2
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('traveler.blend').resolve()))


