import os,sys,time,random,math,subprocess as sp
from pathlib import Path
from math import cos,sin,pi
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import imageio_ffmpeg
BASE=Path(__file__).resolve().parent
from captions import visual,fontpath
from optics import Shot
FF=imageio_ffmpeg.get_ffmpeg_exe()
W,H=540,960
FPS=16
INK='#101729';GOLD='#ffc968';WHITE='#fff2d5';TAN='#bf763c';RED='#e45741';CYAN='#4fdacf'
groups=['نهاية غير متوقعة','حدث بالفعل','لغز سريع','ذكاء وإنسانية','تاريخ ونفس']
stories=[row.split('|') for a in (1,21) for row in (BASE/f'{a}.txt').read_text(encoding='utf8').strip().splitlines()]
@lru_cache(None)
def font(s):return ImageFont.truetype(fontpath,s,layout_engine=ImageFont.Layout.BASIC)
@lru_cache(4096)
def label(text,size,width,fill,stroke):
    v=visual(text)
    while font(size).getlength(v)>width and size>10:size-=1
    p=Image.new('RGBA',(width+12,size*2+16))
    ImageDraw.Draw(p).text((p.width//2,p.height//2),v,anchor='mm',font=font(size),fill=fill,stroke_width=stroke,stroke_fill=INK)
    return p
def txt(im,x,y,s,size,w=450,col=WHITE,stroke=0):
    p=label(s,size,w,col,stroke);im.paste(p,(int(x-p.width/2),int(y-p.height/2)),p)
def colmix(a,b,k):
    from PIL.ImageColor import getrgb
    return tuple(int(x+(y-x)*k) for x,y in zip(getrgb(a),getrgb(b)))
def clip(v):return max(0,min(1,v))
def ease(v):
    v=clip(v);return v*v*(3-2*v)
def poly(d,pts,c):d.polygon(pts,c)
def oval(d,x,y,w,h,c):d.ellipse((x-w,y-h,x+w,y+h),c)
def box(d,x,y,w,h,c,r=6):d.rounded_rectangle((x-w,y-h,x+w,y+h),radius=r,fill=c)
def ln(d,pts,c,w=3):d.line(pts,c,width=max(1,int(w)),joint='curve')
def background(n,world,scene):
    random.seed(n*100+scene)
    im=Image.new('RGB',(W,H))
    d=ImageDraw.Draw(im)
    top,bottom=[('#182442','#bb755f'),('#142543','#417689'),('#241f3a','#7d4546'),('#11293b','#ba976a')][(n+scene)%4]
    for y in range(H):ln(d,[(0,y),(W,y)],colmix(top,bottom,y/H),1)
    for _ in range(160):
        x=random.randrange(W);y=random.randrange(710)
        oval(d,x,y,1,1,'#837473')
    if world in ('sea','space','mountain','snow','shore','farm','track'):
        k={'sea':2,'space':8,'mountain':0,'snow':1,'shore':4,'farm':1,'track':4}[world]
        if world=='space' and n in (17,37):k=6
        im=Shot(k*100+n+scene,W).frame(.37)
        d=ImageDraw.Draw(im)
        if world=='space':
            box(d,270,823,410,144,INK)
            for i in range(11):ln(d,[(270,680),(i*111-285,960)],'#31536a',2)
        if world=='sea':
            for i in range(294,960,6):
                ln(d,[(0,i),(540,i)],colmix('#236880','#071c3a',i/960),6)
            if n==6:
                for x in (90,180,290,360):
                    poly(d,[(x,0),(x+32,0),(x+185,690),(x+155,690)],'#1e435a')
                for x in range(-80,700,210):
                    box(d,x,530,92,120,'#122137');oval(d,x,529,62,62,'#377594');oval(d,x,529,53,53,'#163551')
        if world=='track':
            box(d,270,804,450,220,'#944536')
            for i in range(7):ln(d,[(230+15*i,584),(i*170-260,960)],'#ffe3b0',4)
        if world=='snow':
            box(d,270,815,390,184,'#9baec0')
            for i in range(11):box(d,54*i,640+14*sin(i),35,26,'#544136',12)
    elif world in ('town','station'):
        oval(d,390,301,68,68,'#ffd88c')
        for j in range(16):
            x=j*42-20;y=random.randint(303,550)
            box(d,x,y+216,26,216,random.choice(['#2a3448','#25334b','#364556']),1)
            for h in range(y+18,701,36):
                for a in (-10,10):box(d,x+a,h,4,8,random.choice([GOLD,'#726769','#172940']),1)
        box(d,270,851,360,165,'#414252')
        for j in range(9):box(d,j*85,819,27,4,'#decba7',1)
    else:
        for j in range(6):
            x=32+98*j
            box(d,x,399,44,307,'#473746' if world not in ('office','studio') else '#204556',3)
            box(d,x,392,39,293,top,2)
            if world in ('study','school','home','shop','cafe','office'):
                for h in range(271,670,82):
                    for a in range(6):
                        ht=random.randrange(14,29)
                        box(d,x-32+12*a,h-ht,5,ht,random.choice(['#895244','#4a6867','#af7440','#524564']),1)
                    box(d,x,h,44,4,'#513733',1)
        oval(d,270,340,148,148,'#d59555');box(d,270,514,148,178,'#d59555',0)
        oval(d,270,340,137,137,bottom);box(d,270,514,137,178,bottom,0)
        for x in (207,270,333):ln(d,[(x,200),(x,700)],'#67414b',8)
        if world=='theatre':
            for x in list(range(0,114,18))+list(range(428,550,18)):box(d,x,384,10,375,random.choice(['#7b1c34','#a43b45']))
        if world=='school':
            box(d,270,422,225,153,'#a27149');box(d,270,422,214,142,'#244943')
        if world=='stone':
            for x in range(0,620,94):
                for y in range(220,720,54):box(d,x+(y//54%2)*47,y,45,25,random.choice(['#584850','#736062','#4a4353']))
        box(d,270,830,370,147,'#583942',2)
        for j in range(12):ln(d,[(270,685),(j*143-405,960)],'#402e39',2)
        for x in (65,475):
            ln(d,[(x,0),(x,305)],INK,4);oval(d,x,306,19,35,GOLD);oval(d,x,306,11,24,WHITE)
    if world in ('mountain','shore','farm'):
        poly(d,[(0,672),(540,634),(540,960),(0,960)],'#584345')
        for i in range(80):
            oval(d,random.randrange(540),random.randrange(690,954),7,2,'#886752')
    if world in ('office','cafe','shop','studio'):
        box(d,270,444,235,206,INK)
        for i in range(7):
            box(d,78+i*64,444,29,198,bottom)
            box(d,78+i*64,522,29,110,top)
        if world in ('cafe','shop'):
            box(d,270,611,280,62,TAN);box(d,270,552,290,10,GOLD)
    if world=='home':
        box(d,270,606,229,66,'#763544',29)
        for k in (-1,1):box(d,270+k*116,564,75,52,'#b7774c',15)
    return im.filter(ImageFilter.GaussianBlur(3.2 if scene==0 else 1.65))

# Depth-sorted ellipsoid rig with a perspective camera and animated joints.
Y,X=np.mgrid[-1:1:100j,-1:1:100j]
Z=np.sqrt(np.maximum(0,1-X*X-Y*Y))
shade=np.clip(.45+.51*Z-.32*Y-.26*X+.25*(1-Z)**5,.22,1.20)
@lru_cache(1024)
def sphere(c,w,h):
    from PIL.ImageColor import getrgb
    if w!=100 or h!=100:return sphere(c,100,100).resize((w,h),Image.Resampling.BILINEAR)
    return Image.fromarray(np.dstack([np.clip(shade*v+np.maximum(X-Y-.58,0)*20,0,255) for v in getrgb(c)]+[255*(Z>0)]).astype('uint8'))
def actor(im,n,t,x,y,scale,face,mood,walk,talk,point,guest=False):
    skin=['#f1bf8d','#bd7c55','#f6c99d','#dd9566'][(n+int(guest))%4]
    if n==6 and not guest:skin='#975c46'
    hair=['#332635','#37262a','#1d2535','#4a302a'][n%4]
    if n in (2,19,28,38) or guest and n in (1,4,16):hair='#9d948b'
    coat=['#278890','#a93e46','#d08432','#345482','#387a65','#845078'][(n+guest*2)%6]
    if n in (8,26):coat='#e4e1ca'
    if n==6:coat='#233c58'
    boots='#251f2a';trim=GOLD if n%2 else CYAN
    phase=t*(9 if n==20 else 6.2)+guest*1.5
    stride=sin(phase)*walk
    bob=.045*abs(stride)+.012*sin(3*t)
    parts=[]
    def ball(px,py,pz,r,c,h=None):
        parts.append((pz,(px,py,r,h or r,c)))
    def bone(p,q,r,c):
        for i in range(7):ball(*(a+(b-a)*i/6 for a,b in zip(p,q)),r,c)
    for k in (-1,1):
        foot=(.165*k+.15*k*stride,.103+.14*walk*max(0,k*cos(phase)),.15*k+.21*stride*k)
        knee=(.16*k+.10*stride*k,.47+foot[1]*.24,.105+.12*k*stride)
        bone((.14*k,.86+bob,0),knee,.116,INK);bone(knee,foot,.097,'#29304a')
        ball(foot[0]+.043,foot[1],foot[2],.165,boots,.107)
        hand=(k*(.406+.27*point*(k==1)),.85+bob+.12*stride*k+(.55+.11*sin(t*5))*point*(k==1),.16-.27*k*stride)
        if n in (13,16,34,40) and k==-1 and point>.4:hand=(-.10,1.27,.37)
        elbow=(.38*k,1.09+bob+point*.08,.07)
        bone((.238*k,1.35+bob,0),elbow,.117,coat);bone(elbow,hand,.091,coat)
        ball(*hand,.113,skin);ball(hand[0]-.067*k,hand[1]+.064,hand[2]+.03,.05,skin)
    ball(0,1.075+bob,0,.35,coat,.465)
    for j in range(3):ball(0,1.24+bob-j*.136,.333,.024,trim)
    ball(0,1.44+bob,0,.334,trim,.086)
    center=1.86+bob+.025*sin(t*2.3)
    ball(0,center,0,.467,skin,.452)
    for k in (-1,1):
        ball(.445*k,center-.06,0,.078,skin)
        ball(.179*k+.038,center-.046,.43,.043,INK,.011 if (t+.1*n)%3.13<.12 else .066+.014*(mood==0))
        if (t+.1*n)%3.13>=.12:ball(.179*k+.024,center-.022,.474,.011,WHITE)
        bone((.11*k+.03,center+.06,.443),(.244*k+.03,center+.084+.036*mood,.405),.015,hair)
    ball(.036,center-.124,.454,.042,skin,.037)
    for j in range(9):
        u=j/4-1
        ball(.04+u*.102,center-.211+.047*mood*u*u,.425,.017,'#5f2b35',.011+.044*(1-u*u)*talk)
    if n in (3,5,21,25,34,36) and not guest:
        for k in (-1,1):
            ball(.41*k,center,-.01,.13,hair,.42)
    ball(-.04,center+.219,-.048,.481,hair,.308)
    for j in range(-3,4):ball(j*.12,center+.253+.053*cos(j*1.42+n),.24,.121,hair)
    if n in (1,4,5,6,8,13,14,16,20,26,28,31,32,33,40) and not guest:
        color=WHITE if n in (4,8,26) else INK if n in (1,6,16,40) else coat
        ball(0,center+.35,.02,.516,color,.257)
        ball(.033,center+.234,.39,.512,color,.069)
        ball(0,center+.37,.46,.066,trim)
    d=ImageDraw.Draw(im)
    oval(d,x,y+3,scale*.44,scale*.076,'#242033')
    yaw=.29+.095*sin(t*1.88)
    for depth,(px,py,r,h,c) in sorted(parts,key=lambda a:a[0]):
        dx=(px*cos(yaw)+depth*sin(yaw))*face
        f=scale*4.6/(4.6-depth*cos(yaw)+px*sin(yaw))
        w=max(2,2*round(f*r));hh=max(2,2*round(f*h))
        p=sphere(c,w,hh)
        im.paste(p,(round(x+dx*f-w/2),round(y-1.22*scale-(py-1.22)*f-hh/2)),p)

def prop(n,t,u):
    im=Image.new('RGBA',(320,320))
    d=ImageDraw.Draw(im)
    a,b=160,151
    if n in (1,29,23):
        box(d,a,b,105,130,GOLD);box(d,a,b,94,119,INK);box(d,a,b,84,106,'#5597aa')
        oval(d,a,230,74,46,RED);oval(d,a,b-10,62,66,'#f1bd84');oval(d,a,101,65,35,INK)
        for k in (-1,1):oval(d,a+k*24,144,6,10,INK)
        d.arc((134,146,186,179),14,164,fill=INK,width=4)
        if n==23:ln(d,[(95,180),(150,79)],WHITE,8);ln(d,[(109,201),(160,102)],WHITE,3)
        if n==29:txt(im,160,268,'٣ + ١' if u>.63 else '؟',30,160)
    elif n in (2,17,22,38):
        box(d,a,b,113,135,GOLD if n!=38 else '#625b5c');box(d,a,b,105,127,WHITE if n!=38 else '#887d6d')
        txt(im,160,62,{2:'الوصية',17:'1835',22:'النهاية',38:'رشيد'}[n],31,190,INK)
        if not (n==22 and u>.48):
            for i in range(8):ln(d,[(86,103+i*18),(235-30*(i%3),103+i*18)],INK,5)
        if n==17:oval(d,a,b,58,58,'#7b8498');oval(d,a-12,b-18,26,26,'#555971')
        if n==2 or n==22:ln(d,[(131,247),(175,226),(153,257),(219,232)],RED,4)
    elif n in (3,21):
        box(d,a,b,85,143,'#080f1d',22);box(d,a,b,76,129,'#295365',14)
        if n==3:
            box(d,a,136,60,42,WHITE);ln(d,[(101,96),(160,148),(219,96)],TAN,6)
            txt(im,a,219,'أبي',30,120)
        else:
            for j in range(6):
                y=61+j*35;oval(d,a,y,15,15,GOLD if j==3 and u>.3 else INK)
                txt(im,a,y,str(j+1) if j!=3 or u>.3 else '؟',20,30,INK if j==3 and u>.3 else WHITE)
    elif n in (4,35):
        oval(d,160,213,133,51,WHITE);oval(d,160,210,108,34,'#8897ad')
        if n==4:
            oval(d,a,178,90,45,'#e39d44')
            for j in range(5):oval(d,105+j*26,168+8*sin(j),9,4,WHITE)
        else:
            oval(d,230,171,43,39,WHITE);oval(d,229,170,26,24,INK)
            box(d,150,167,70,61,WHITE,29);oval(d,150,110,70,26,WHITE);oval(d,150,110,60,20,'#563322')
        for j in range(3):ln(d,[(117+36*j+5*sin(k+t*4),97-k*9) for k in range(8)],'#ffefd3',3)
    elif n in (5,20,32):
        c=GOLD if n==5 else RED if n==20 else CYAN
        box(d,a,174,142,53,c,19);box(d,a,119,103,51,c,22)
        for j in range(3):box(d,92+j*68,113,28,31,INK)
        for x in [75,243]:
            oval(d,x,221,34,34,INK);oval(d,x,221,19,19,WHITE)
            ln(d,[(x,221),(x+17*cos(t*7),221+17*sin(t*7))],INK,5)
        box(d,294,176,11,11,WHITE)
        if n==32:txt(im,a,177,'23:50' if u>.45 else '00:10',33,168,INK)
    elif n in (6,8):
        if n==6:
            oval(d,a,b,110,114,GOLD);oval(d,a,b,94,100,INK);oval(d,a,b,74,78,'#377792')
            for j in range(8):oval(d,160+88*cos(j*pi/4),151+92*sin(j*pi/4),5,5,WHITE)
            for j in range(4):box(d,130+19*j,139+7*abs(j-1),8,34,'#d2926c')
            oval(d,a,184,37,39,'#d2926c');ln(d,[(131,184),(104,155)],'#d2926c',15)
        else:
            poly(d,[(125,205),(86,261),(97,171),(160,111),(223,171),(234,261),(195,205)],RED)
            box(d,a,153,45,88,WHITE,29);poly(d,[(115,108),(160,21),(205,108)],RED)
            oval(d,a,145,25,25,INK);oval(d,a,145,17,17,CYAN)
            poly(d,[(135,230),(160,278+21*sin(t*20)),(185,230)],GOLD)
    elif n==7:
        oval(d,154,189,118,65,GOLD);oval(d,209,116,60,60,GOLD);oval(d,221,100,9,10,INK)
        oval(d,267,128,36,15,'#f67516');oval(d,136,187,62,36,'#f6a42a')
    elif n in (9,12,19,28,37):
        oval(d,a,b,126,126,GOLD);oval(d,a,b,112,112,'#1f3b50')
        for j in range(12):oval(d,a+98*sin(j*pi/6),b-98*cos(j*pi/6),5,5,GOLD)
        if n==9:
            oval(d,a,b,67,67,GOLD);txt(im,160,155,'شرق',27,130,INK)
        elif n==28:txt(im,160,151,'68',78,130)
        elif n==37:
            for j in range(16,99,7):d.ellipse((a-j,b-j,a+j,b+j),outline=GOLD,width=2)
            oval(d,a,b,26,26,GOLD);oval(d,a,b,5,5,INK)
        else:
            for r,ang in [(55,1.70 if n==12 else t*.2),(90,pi/2 if n==12 else t*1.3)]:
                ln(d,[(a,b),(a+r*sin(ang),b-r*cos(ang))],WHITE,8)
            oval(d,a,b,11,11,GOLD)
    elif n in (10,11,18,30):
        count=2 if n in (11,18) else 3
        for j in range(count):
            x=160+(j-(count-1)/2)*101
            h=105 if count==2 else 57
            c=CYAN if (u>.76 and j=={10:1,11:0,18:1,30:1}[n]) else TAN
            box(d,x,162,46,h,c,4);box(d,x,162,39,h-10,'#442f36')
            txt(im,x,156,str(j+1),46,73)
            if count==2:oval(d,x+28,185,6,6,GOLD)
            if n==30 and j==1:oval(d,x,204,29,8,'#409ade')
            if n==10 and j==1 and u>.75:oval(d,x,69,18,18,GOLD);ln(d,[(x,69),(x+50,69),(x+50,87)],GOLD,9)
    elif n in (13,31):
        if n==13:
            for j in range(8):oval(d,a,232-j*16,86,28,'#b66e27');oval(d,a,228-j*16,83,27,GOLD)
            txt(im,160,117,'30',37,106,INK)
        else:
            ln(d,[(160,65),(160,245)],GOLD,11);ln(d,[(94,246),(226,246)],GOLD,13)
            for k in (-1,1):
                x=160+91*k;v=74+k*(20 if u>.58 else 0)
                ln(d,[(160,74),(x,v)],WHITE,6)
                ln(d,[(x-49,v+103),(x,v),(x+49,v+103)],WHITE,3)
                box(d,x,v+108,49,8,TAN)
                for j in range(3):oval(d,x-29+29*j,v+86,14,14,GOLD)
    elif n==14:
        for k in (-1,1):
            dx=k*(47+21*sin(t*7))
            oval(d,160+dx,242,33,33,RED);oval(d,160+dx,242,19,19,INK)
            ln(d,[(160+dx,224),(160-dx,39)],WHITE,11)
        oval(d,160,132,10,10,GOLD)
    elif n==15:
        box(d,a,b,143,98,INK)
        for j in range(5):
            ht=(j+1)*25*ease((t%3)*1.5)
            box(d,63+j*48,226-ht/2,16,ht/2,CYAN)
        ln(d,[(43,173),(103,125),(154,143),(256,71)],GOLD,6)
    elif n==16:
        ln(d,[(96,26),(160,181),(223,26)],RED,36)
        oval(d,a,197,83,83,GOLD);oval(d,a,197,68,68,TAN);txt(im,160,201,'1',80)
    elif n==24:
        box(d,160,114,89,70,TAN);box(d,160,199,102,18,'#98402f')
        for k in (-1,1):ln(d,[(160+78*k,210),(160+85*k,277 if k==-1 else 240)],TAN,16)
        txt(im,160,113,'♥',67,160,RED)
    elif n in (25,26,33):
        if n==25:
            for k in (-1,1):poly(d,[(160+k*75,132),(160+k*64,34),(160+k*11,92)],'#b0a9a8')
            oval(d,160,124,82,63,'#b0a9a8')
            for k in (-1,1):oval(d,160+k*36,114,10,14,INK)
            oval(d,160,140,7,5,RED)
        else:box(d,160,88,49,45,WHITE);box(d,160,88,32,28,INK)
        box(d,160,195,109,72,TAN if n!=26 else WHITE);box(d,a,157,123,17,GOLD)
        if n==33:oval(d,219,242,12,8,INK)
    elif n==27:
        box(d,160,145,84,100,'#9c6550');oval(d,160,48,84,23,'#b69174')
        for j in range(5):ln(d,[(76,79+j*38),(244,79+j*38)],INK,5)
        oval(d,160,251,140,12+21*abs(sin(t)),'#643126')
    elif n==34:
        box(d,160,113,51,79,WHITE,51);d.arc((83,42,237,222),0,180,fill=GOLD,width=9)
        for j in range(5):ln(d,[(127,68+j*21),(193,68+j*21)],INK,5)
        ln(d,[(160,221),(160,268)],GOLD,11);ln(d,[(94,269),(226,269)],GOLD,12)
    elif n==36:
        box(d,a,197,109,58,'#f7c5af');box(d,a,161,111,24,WHITE)
        for k in (-1,0,1):
            box(d,160+52*k,107,7,29,RED);oval(d,160+52*k,63,9,17+3*sin(t*6),GOLD)
        txt(im,160,211,'سامي',36,170,INK)
    elif n==39:
        ln(d,[(160,120),(160,286)],WHITE,13)
        if u<.55:poly(d,[(36,49),(284,49),(160,234)],RED);poly(d,[(72,70),(248,70),(160,198)],WHITE)
        else:poly(d,[(160+108*cos((i+.5)*pi/4),139+108*sin((i+.5)*pi/4)) for i in range(8)],RED);txt(im,160,137,'قف',58)
    elif n==40:
        oval(d,a,b,86,36,WHITE);oval(d,224,119,30,30,WHITE)
        poly(d,[(245,110),(280,119),(245,128)],GOLD);oval(d,228,113,5,5,INK)
        poly(d,[(187,157),(75,36+51*sin(t*7)),(124,172)],'#e9dfcc')
        ln(d,[(264,125),(253,182)],'#72995b',6)
    return im

def clock(s):
    h,m,s=s.replace(',','.').split(':');return int(h)*3600+int(m)*60+float(s)
def read(n):
    src=Path.cwd()
    cues=[]
    for entry in (src/'voice.srt').read_text(encoding='utf8').strip().split('\n\n'):
        _,stamp,*lines=entry.splitlines()
        a,b=map(clock,stamp.split(' --> '));cues.append((a,b,' '.join(lines)))
    mp=src/'voice.mp3'
    pcm=np.frombuffer(sp.check_output([FF,'-loglevel','error','-i',str(mp),'-ar','8000','-ac','1','-f','f32le','-']),dtype='<f4')
    speed=max(1.02,len(pcm)/8000/44.25)
    return [(a/speed,b/speed,line) for a,b,line in cues],len(pcm)/8000/speed+.18,speed,pcm,mp
def select(n,t,u):
    if u<.09:return 0
    if u<.21:return 1
    if u<.31:return 2
    if u<.43:return 3
    if u<.55:return 4
    if u<.66:return 5
    if u<.78:return 6
    if u<.90:return 7
    return 8
def scene(n):
    title,hook,body,cta,world,item=stories[n-1]
    cues,D,speed,pcm,mp=read(n)
    group=((n-1)%20)//4
    backgrounds=[background(n,world,j) for j in range(3)]
    Y,X=np.ogrid[-1:1:96j,-1:1:54j]
    mask=Image.fromarray((255-np.clip((X*X+Y*Y)**1.6*30,0,126)).astype('uint8')).resize((W,H)).convert('RGB')
    def frame(idx):
        t=idx/FPS;u=t/D;j=select(n,t,u)
        phrase=next((line for a,b,line in cues if a<=t<b),'')
        bg=backgrounds[j%3]
        im=bg.copy()
        d=ImageDraw.Draw(im)
        if world in ('space','sea','snow') or n==30:
            for k in range(34):
                x=(99*k+17*t)%W;y=(k*113+t*(-36 if world=='sea' else 76))%H
                if n==30:ln(d,[(x,y),(x-5,y+17)],'#7291af',2)
                elif world=='sea':d.ellipse((x,y,x+6,y+6),outline='#75aec3')
                else:oval(d,x,y,1+(k%2),1+(k%2),WHITE)
        pos=int(t*speed*8000)
        amp=clip(float(np.std(pcm[pos:pos+330]))*6) if pos<len(pcm)-330 else 0
        mood=-1 if u<.5 or n in (6,27,40) else 1
        if n in (6,27,40):mood=0
        walk=1 if j in (1,4) and n not in (6,8,12,17,19,26,27,28,37) else 0
        point=clip(.5+.65*sin(t*2.4)) if j in (0,2,3,5,6,7,8) else 0
        if j in (0,8):
            actor(im,n,t,267+9*sin(t),842,212+7*sin(t),1,mood,0,amp,point)
        elif j in (3,6):
            actor(im,n,t,144+13*sin(t),731,154,1,mood,walk,amp,point)
            other=13 if n==18 and u>.37 else n
            actor(im,other,t,401,731,124 if n in (13,25,33,36) else 147,-1,1 if j==6 else 0,0,amp if j==6 else 0,1-point,True)
        else:
            x=(164+59*sin(t*1.44)) if walk else 132
            if n==20:x=74+(t%4)*60
            actor(im,n,t,x,726,151,1,mood,walk,amp,point)
        if j not in (0,8):
            p=prop(n,t,u)
            sz=round([0,202,268,125,219,263,158,241][j]+13*sin(t*2))
            cx=360+12*sin(t) if j not in (3,6) else 270
            cy=(498+13*sin(3*t)) if j not in (3,6) else 628+13*sin(t*3)
            if n==8:cy=630-(t%4)*70
            if n==26:cy=467+108*sin(t*1.65)
            if n in (5,20,32) and j==4:cx=60+(t%4)*98;cy=682
            p=p.resize((sz,sz),Image.Resampling.BILINEAR)
            if n in (2,3,7,8,14,21,24,25,26,33,35,40):p=p.rotate(9*sin(t*2.8),Image.Resampling.BILINEAR,expand=True)
            im.paste(p,(int(cx-p.width/2),int(cy-p.height/2)),p)
        if n==18 and j==3:
            v=clip((u-.31)/.12)
            cx=round(-170+v*880)
            if v>.68:actor(im,13,t,401,731,147,-1,0,0,amp,point,True)
            box(d,cx,487,141,277,TAN);box(d,cx,487,122,252,'#533331');oval(d,cx+99,500,12,12,GOLD)
        im=ImageChops.multiply(im,mask)
        d=ImageDraw.Draw(im)
        # Screen-safe Arabic. Preserve word timing and brand the viewer prompt.
        txt(im,270,101,groups[group]+'   •   '+str(n).zfill(2),22,345,GOLD,2)
        if j==0:
            txt(im,270,184,title,37,457,WHITE,4)
            box(d,270,231,45,2,GOLD)
        if phrase:
            txt(im,265,282 if j==0 else 201,phrase,36,436,'#ffdf98' if j==8 else '#ffffff',4)
        if j==8:
            spread=ease((u-.90)*34)
            box(d,263,767,184,45,INK,17)
            for side in (-1,1):
                poly(d,[(118,767),(118+side*34*spread,744),(118+side*17,771),(118,781)],GOLD)
            poly(d,[(111,767),(120,757),(133,757),(123,764),(117,789)],WHITE)
            txt(im,291,765,'لايك ومتابعة لقصة جديدة',24,257,WHITE)
        else:
            txt(im,262,804,'R E A V E N   /   M E D I A',15,270,WHITE,1)
        box(d,270,840,145,2,'#433941')
        ln(d,[(125,840),(125+290*u,840)],GOLD,4)
        return im
    return D,mp,speed,frame

def encode(n,renderer=scene):
    dest=Path('draft.mp4')
    start=time.time()
    D,mp,speed,frame=renderer(n)
    temp=Path('temp.mp4')
    frames=math.ceil(D*FPS)
    proc=sp.Popen([FF,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-s','540x960','-r',str(FPS),'-pix_fmt','rgb24','-i','-','-i',str(mp),'-vf','scale=1080:1920:flags=bicubic,format=yuv420p','-af',f'highpass=f=72,loudnorm=I=-16:TP=-2:LRA=8,aresample=44100,atempo={speed},apad=pad_dur=0.5','-c:v','libx264','-preset','ultrafast','-threads','2','-crf','20','-c:a','aac','-b:a','144k','-movflags','+faststart','-shortest',str(temp)],stdin=sp.PIPE)
    for i in range(frames):
        pic=frame(i)
        proc.stdin.write(pic.tobytes())
    proc.stdin.close()
    if proc.wait():raise ValueError('ffmpeg')
    temp.replace(dest)
    print(n,round(D,2),round(time.time()-start,1),flush=True)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):encode(n)