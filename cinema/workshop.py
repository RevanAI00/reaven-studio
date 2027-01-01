from vertical import *
from season import episode,settings
import vertical
blue='#193951';orange='#ff813c';mint='#6ae3cd';wood='#ad6642'
def studio():
 im=Image.new('RGB',(540,960),INK);d=ImageDraw.Draw(im)
 for y in range(960):
  r=1-abs(y-400)/620
  ln(d,[(0,y),(540,y)],(14+int(15*r),19+int(45*r),30+int(54*r)),1)
 for x in range(6,540,24):
  for y in range(190,670,24):oval(d,x,y,2,2,'#36576a')
 for x in [33,500]:
  ln(d,[(x,0),(x,134)],INK,4);oval(d,x,145,11,12,GOLD)
  poly(d,[(x-23,143),(x-9,119),(x+9,119),(x+23,143)],wood)
 for y in [336,500]:
  box(d,59,y,63,6,wood)
  for i in range(4):
   x=i*28+15;h=16+i*3
   box(d,x,y-h-6,11,h,[mint,orange,WHITE,GOLD][i]);box(d,x,y-7-2*h,10,4,INK)
 for j in range(9):
  y=660+j*32;box(d,270,y,275,16,['#854a36','#985638'][j%2],0)
  for k in range(4):ln(d,[(k*160,y+5),(k*160+90,y+4)],'#a96644',1)
 box(d,270,745,275,49,'#172738')
 return im
def art(i,t,s,u,r=0):
 a,b=settings(i,r)
 im=Image.new('RGBA',(360,360));d=ImageDraw.Draw(im)
 def car(x,y,z):
  box(d,x,y-16,42,14,RED);box(d,x-4,y-32,24,12,orange)
  box(d,x-5,y-34,18,7,mint);ln(d,[(x,y-42),(x,y-24)],INK,3)
  for a in [x-26,x+26]:
   oval(d,a,y-4,13,13,INK);oval(d,a,y-4,7,7,WHITE)
   ln(d,[(a,y-4),(a+6*cos(z),y-4+6*sin(z))],wood,3)
 def circle(x,y,r,c):oval(d,x,y,r,r,c)
 if i==1:
  for x in [180-b/2-32,180+b/2+32]:
   for j in range(4):
    box(d,x,305-24*j,38,11,[orange,blue,mint,RED][j]);box(d,x,305-24*j,32,6,WHITE)
  dent=77*ease((u-.43)*3) if s==1 else 0
  for j in range(a):
   x=32+j*296/a;h=(ease(u*1.5) if s==2 else float(s!=1))*17
   y=218+dent*sin(j*pi/a)
   poly(d,[(x,y),(x+296/a,y),(x+296/a,y-h),(x,y-h)],[WHITE,'#b8c7e9'][j%2])
  ln(d,[(32+296*j/a,220+dent*sin(j*pi/a)) for j in range(a+1)],WHITE,5)
  if s!=2:car(180 if s!=3 else 80+193*ease(u),195+dent+(18 if s==1 else 0),t*6)
  else:
   for k in range(a):
    x=32+296*k/a;ln(d,[(x,126),(x+148/a,126-h),(x+296/a,126)],GOLD,4)
 elif i in (2,4):
  fade=ease(u*3) if s==3 else int(s==4);merge=ease((u-.38)*2) if s==3 else int(s==4)
  for k in range(2):
   y=99+k*162+(1-2*k)*81*merge
   if i==2:
    for j in range(a):
     angle=j*2*pi/a;rad=45+20*k
     circle(180+rad*cos(angle),y+rad*sin(angle),(8 if not k else b)*(1-fade),mint)
    circle(180,y,21,orange)
   else:
    ln(d,[(95,y),(265,y)],GOLD,7)
    for x,m in [(95,1),(265,-1)]:
     for side in [-1,1]:ln(d,[(x,y),(x+m*(1-2*k)*a*(1-fade),y+side*b*(1-fade))],mint,6)
  if s==4:txt(im,180,250,'نفس المقاس!',28,290,GOLD)
 elif i==3:
  go=ease((u-.38)*1.8) if s in (2,3) else u if s==0 else 0
  direction=-1 if s==2 else 1
  x=175+direction*105*go
  ln(d,[(8,268),(350,268)],WHITE,3)
  car(x,259,t*go*9)
  if s!=1 or u>.35:
   ln(d,[(x,186),(x,211),(x-direction*68,211)],mint,b)
   box(d,x,211,8,9,GOLD)
   r=(a if r else 54)*(1-go*.8)*(ease((u-.35)*3) if s==1 else 1)
   oval(d,x,186-r,r,r*1.12,'#ff7258');oval(d,x-r*.4,186-r*1.4,r*.14,r*.29,'#ffcfa4')
   if 0<go<1:
    for j in range(3):
     p=x-direction*(74+22*((t*5+j/3)%1));ln(d,[(p,199+j*12),(p-direction*14,199+j*12)],WHITE,3)
  if s>=3:
   for j in range(8):box(d,328,155+j*14,6,7,WHITE if j%2 else INK,0)
 elif i==5:
  for j in range(10):box(d,294,316-j*29,24,14,wood if j%2 else orange,3)
  box(d,207,38,113,10,wood)
  q=(.5-.48*cos(2*pi*u)) if s==2 else ease(u*2) if s==3 else .5+.44*sin(t*2) if s==0 else int(s==4)
  y=232-a*q
  circle(168,79,35,GOLD);circle(168,79,27,blue);circle(168,79,7,WHITE)
  for j in range(6):
   theta=pi*j/3+q*4;ln(d,[(168,79),(168+26*cos(theta),79+26*sin(theta))],GOLD,4)
  ln(d,[(133,79),(133,153+a*q)],WHITE,4);circle(133,153+a*q,9,RED)
  ln(d,[(203,79),(203,y),(168,y+33),(238,y+33),(203,y)],WHITE,4)
  if s in (2,3):
   box(d,83,153+a*q,41,14,'#278890')
   circle(128,153+a*q,17,'#f1bf8d')
  if s>=3:
   for j in range(b):circle(176+14*(j%5),y+24-14*(j//5),7,mint)
  box(d,203,y+58,44,26,orange);box(d,203,y+58,9,25,wood)
 elif i==6:
  w=abs(cos(min(1,u/.62)*pi*2*a)) if s==3 and u<.62 else 1
  for k in range(2):
   x=180+(k*2-1)*84*(1-ease(u*2) if s==2 else int(s==1))
   z=90 if s!=1 else 70
   if s!=1:ln(d,[(180,181),(180,320)],wood,12)
   if k==0 or s==1:oval(d,x,161,z*w,z,WHITE)
   if k and (s!=3 or u<.87): 
    oval(d,x,165,z*.83*w,55,'#80dbef');box(d,x,120,z*.69*w,5,blue)
    for j in range(3):circle(x+28*w,141-j*7,2,WHITE)
   if k==0 and s==1:
    oval(d,x,169,32,18,orange);circle(x+16,164,4,INK)
  if s!=1:
   oval(d,180,169,b*w/2,21,orange);circle(180+20*w,165,4,INK)
   poly(d,[(149+31*(1-w),169),(180-58*w,149),(180-58*w,189)],RED)
  if s==3:
   # Fingers turning the rod
   box(d,155+18*sin(18*t),298,44,19,'#278890')
   oval(d,179,296,23,21,'#f1bf8d')
   oval(d,190,290,14,9,'#ffcea3')
  if s==2:
   box(d,80,97,32,44,WHITE);box(d,80,150,10,12,orange);txt(im,80,95,'غراء',19,57,INK)
   for j in range(3):circle(80,164+(u*50+j*14)%50,4,mint)
 elif i==7:
  box(d,178,55,85,40,mint);box(d,178,94,10,18,WHITE)
  box(d,178,106,24,8,orange)
  elapsed=u*b if s==3 else t
  for j in range(a):
   y=120+120*((elapsed+j/a)%1)
   oval(d,178,y,4,6,CYAN)
  box(d,178,270,49,41,WHITE);box(d,178,277,43,28,mint)
  txt(im,180,275,str(round(elapsed*a)) if s==3 else 'ماء',24,76,INK)
 elif i==8:
  q=ease(u*2) if s==3 else int(s==4)
  for k,v in enumerate((a,b)):
   x=95+170*k;box(d,x,180,84*(1-q),119*(1-q),(v,v,v))
   box(d,x,180,39,39,'#8b8b8b')
 elif i==9:
  for k,n in enumerate((a,b)):
   rad=n*3;sign=1-2*k;x=150-sign*rad
   rot=t*1.8*sign*a/n+(pi+pi/n if k else 0)
   poly(d,[(x+(rad+dr)*cos(rot+2*pi*j/(4*n)),180+(rad+dr)*sin(rot+2*pi*j/(4*n))) for j in range(4*n) for dr in [4 if j%4 in (0,3) else -4]],orange if not k else mint)
   circle(x,180,12,INK);circle(x+rad*.64*cos(rot),180+rad*.64*sin(rot),6,WHITE)
   txt(im,x,295,str(n),22,60)
 elif i==10:
  q=ease(u*2) if s==3 else int(s==4)
  if not q:
   for k in [-1,1]:ln(d,[(180+k*a/2,30),(180+k*143,326)],mint,6)
  for k in [-1,1]:
   y=180+k*(85-76*q);ln(d,[(180-b/2,y),(180+b/2,y)],orange,10)
 elif i==11:
  q=0 if s==1 else ease(u*2) if s==2 else 1-2*ease(u*2) if s==3 else -1 if s==4 else 1
  poly(d,[(180,141),(133,306),(227,306)],mint)
  delta=q*(b-a)*2.3
  ln(d,[(72,141-delta),(288,141+delta)],GOLD,10)
  for k in [-1,1]:
   x=180+k*108;y=141+k*delta
   ln(d,[(x-54,y+106),(x,y),(x+54,y+106)],WHITE)
   box(d,x,y+106,56,6,orange)
   if s!=1:
    box(d,x,y+77,32,22,blue)
    txt(im,x,y+77,str(a if k*q<0 else b),20,60)
 else:
  box(d,180,169,157,110,mint)
  for j in range(a):
   x=40+(j*280/a-b*(0 if s==1 else t if s!=3 else 0))%280
   oval(d,x,178,14,24,'#347566')
  box(d,180,235,157,43,'#3586c0')
  poly(d,[(120,201),(240,201),(211,230),(148,230)],wood)
  poly(d,[(180,98),(180,190),(122,190)],WHITE)
  if s>=3:ln(d,[(180,232),(180,293)],GOLD,4)
  for x in [25,335]:box(d,x,170,10,120,wood)
 return im

def workshop(i,r=0):
 cues,D,speed,pcm,mp=read(i)
 title,*parts=episode(i,r)
 total=sum(len(p.split()) for p in parts)
 def mark(n):
  count=0
  for a,b,line in cues:
   count+=len(line.split())
   if count>n:return a
  return D
 marks=[0]+[mark(sum(len(p.split()) for p in parts[:j])) for j in range(1,5)]+[D]
 base=studio()
 def frame(k):
  t=k/vertical.FPS
  s=max(j for j in range(5) if marks[j]<=t);u=clip((t-marks[s])/max(.01,marks[s+1]-marks[s]))
  im=base.copy();d=ImageDraw.Draw(im)
  pos=int(t*speed*8000);amp=min(1,float(np.abs(pcm[pos:pos+420]).sum())/24)
  txt(im,270,90,'ورشة سالم   /   '+str(r*12+i).zfill(2),23,360,GOLD,1)
  txt(im,270,153,title,33,430,WHITE,1)
  close=s in (1,2,3) and .2<u<.91
  scale=1.17 if close else .83
  x=273 if close else 357
  y=436+6*sin(t*2)
  w=int(360*scale)
  box(d,x,y,w/2+9,w/2+9,'#101c31',26)
  box(d,x,y,w/2+5,w/2+5,'#356077',22)
  box(d,x,y,w/2,w/2,blue,20)
  lay=art(i,t,s,u,r).resize((w,w),Image.Resampling.LANCZOS)
  im.paste(lay,(int(x-w/2),int(y-w/2)),lay)
  if not close:
   point=.68+.3*sin(t*4)
   actor(im,12,t,103+6*sin(t*2),691,165,1,1 if s in (0,3,4) else 0,0,amp,point)
   # The pointer tracks the moving demonstration.
   start=(int(103+6*sin(t*2)+165*(.4+.27*point)),int(691-165*(.85+(.55+.11*sin(t*5))*point)))
   tip=(int(305+19*sin(t*3)),int(y+44*cos(t*2)))
   ln(d,[start,tip],GOLD,5);oval(d,*tip,6,6,RED)
  line=next((line for a,b,line in cues if a<=t<=b+.06),'')
  txt(im,270,744,line,35,443,WHITE,1)
  txt(im,270,818,'تابع سالم لتجربة جديدة' if s==4 else 'R E A V E N   /   M E D I A',19,380,GOLD,1)
  ln(d,[(97,851),(443,851)],blue,4);ln(d,[(97,851),(97+346*t/D,851)],GOLD,4)
  return im
 return D,mp,speed,frame

def make(i,r=0):
 vertical.encode(i,lambda n:workshop(n,r))
