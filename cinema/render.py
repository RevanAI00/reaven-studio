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
tempo=max(1.0,duration("voice.mp3")/44)
D=duration('voice.mp3')/tempo+.35
assert 20<=D<=45,D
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
def render(frame):
    global active_frame
    active_frame=frame
    points.clear()
    t=frame/F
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
    step=sin(k)*walk
    bob=(.09 if running else .045)*abs(step)+.012*sin(t*3)
    react=max((smooth((t-a+.35)/.5)*smooth((b+.55-t)/.6) for a,b,line in cues
               if any(w in line for w in ('فكر','تذكر','يلوم','العتاب','قلب','سالم','تأمل','ندم','خاف','المغفرة'))),default=0)
    look=space and not tree_demo and (act or 'القمر' in phrase)
    tilt=.03*sin(t*2)+.072*react-(.096 if look else 0)
    gesture=smooth((t-cut1)/.7) if act==1 else smooth((t-cut2)/.75)
    reach=smooth((t-cut2-1.3)/1.5) if meet else 0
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
        limb('arm'+s,(0,.24*i,1.36+bob),elbow,.105,coat)
        limb('sleeve'+s,elbow,wrist,.096,coat)
        ball('hand'+s,wrist,(.132,.088,.074) if act and i==-1 else .108,cream)
        if act and i==-1:
            ball('thumb',(wrist[0]-.01,wrist[1]-.053,wrist[2]+.062),.048,cream)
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
    if meet:
        # A contemporary friend faces Salem across the terrace.
        other_start=len(points)
        Xf=1.43
        hf=1.78+.025*sin(t*3+.5)
        green=(58,111,94)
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
        ball('otherHair',(Xf+.065,0,hf+.227),(.45,.45,.279),(65,42,47))
        for j in range(7):
            ball('otherCurl'+str(j),(Xf-.29,.104*(j-3),hf+.22+.05*sin(j)),.12,(65,42,47))
        ball('otherCollar',(Xf,0,1.411),(.32,.34,.12),(245,177,69))
        if together:
            adjusted=[]
            for pos,rad,color in points[other_start:]:
                px,py,pz=pos
                adjusted.append(((1.22+.76*(px-1.43),py*.76,pz*.76),tuple(r*.76 for r in rad),color))
            points[other_start:]=adjusted
    lx,ly,lz=hand
    lx+=.064*sin(k+.4)
    lz-=.32
    if running or act:
        lx,ly,lz=(-.56,-.24,.22)
    else:
        limb('chain',hand,(lx,ly,lz+.14),.018,ink)
    if not running:
        ball('fire',(lx,ly,lz),(.11,.11,.164),(255,231,127))
    for i in (() if running else (-1,1)):
        ball('cap'+str(i),(lx,ly,lz+.15*i),(.147,.147,.048),(112,64,29))
        limb('wire'+str(i),(lx+.10*i,ly-.047,lz-.14),(lx+.10*i,ly-.047,lz+.14),.012,ink)
    # camera cuts
    angle,dist,target,elev=[(-.78+t*.065,3.65,1.39,.04),(-2.36,6.4,1.05,.34),(-.33,3.37,1.5,.025),(-1.42,3.19,.62,.14),(-1.8+.49*sin(t*.53),5.32,1.13,.09),(-2.95,7.7,1.31,.23),(-.5-.7*(u-.7)*3,4.62,1.19,.04),(-1.54,5.4+(u-.9)*19,1.15,.14)][sum(u>v for v in (.14,.245,.385,.475,.612,.745,.903))]
    if act==1:
        angle,dist,target,elev=(-1.35+.34*sin(t*.65),4.95-.83*gesture,1.30,.055)
    if act==2:
        angle,dist,target,elev=(-1.57+.15*sin(t*.59),6.55 if meet else 5.45,1.12,.075)
    if space and act==1:dist=5.45
    if act==1 and late and not space and not running:
        angle,dist,target,elev=(-.68+.09*sin(t),3.92,1.38,.06)
    if meet and finale:dist=5.6 if not race else 7.75
    if together:angle=-1.56+.12*sin(t)
    if tree_demo:angle,dist,target,elev=(-1.6+.61*sin(t*1.3),6.5,1.1,.17)
    if together:dist=7.1 if brook else 6.55
    front=Vector((cos(angle)*cos(elev),sin(angle)*cos(elev),sin(elev)))
    right=Vector((-sin(angle),cos(angle),0))
    up=front.cross(right)
    cam=Vector((.70 if meet or tree_demo else .105,0,target))+front*dist
    scene.camera.location=cam
    scene.camera.rotation_euler=(-front).to_track_quat('-Z','Y').to_euler()
    if frame%4==0:
        for prop in ('location','rotation_euler'):scene.camera.keyframe_insert(data_path=prop,frame=active_frame+1)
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
    if not running:paste(im,glow,X,Y,2*f,.5*f)
    im=im.resize((1080,1920),Image.Resampling.BILINEAR)
    d=ImageDraw.Draw(im)
    for (X,Y,f),r,c in sorted(((proj(p),r,c) for p,r,c in points),key=lambda v:v[0][2]):
        w=math.hypot(r[0]*right.x,r[1]*right.y)
        paste(im,sphere(c),2*X,2*Y,4*w*f,4*r[2]*f)
    X,Y,f=proj((lx,ly,lz))
    if not running:paste(im,glow,X*2,Y*2,2.92*f,2.92*f)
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


