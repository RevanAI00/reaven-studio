"""Procedural establishing shots. Coordinates are fractions of frame width."""
from math import sin,cos,pi
import random,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageOps

THEMES=('summit','forest','river','dunes','dawn','village','moon','crescent','stars','crater')
AR=('قمم جبلية','غابة','مجرى ماء','كثبان','شروق','قرية','القمر','هلال','نجوم','فوهات')
WORDS=('جبل قمة مرتفع صخرة وادي القمة','غصن أشجار شجرة غابة حطب','ماء البحر جدول الماء نهر بئر','رمل صحراء مسافر الطريق الرحلة','تشرق الشمس الفجر صباح الضوء','قرية بيت كوخ مدينة بيوت','القمر قمري الملامح دوران','هلال الهلال المضاء','النجوم سماء ليل ظلام الظلمات','فوه حفرة جليد سطحه سطح القطب')
def spec(i):
    if not 0<=i<10000:raise ValueError(i)
    group,n=divmod(i%1000,100)
    n+=100*(i//1000)
    return dict(id=i+1,theme=THEMES[group],label=AR[group],seed=17411+i*137,
                move=('pan-west','pan-east','push','pull','rise')[n%5],take=n//5+1)
def shot_id(group,n):
    return (n//100%10)*1000+group*100+n%100

def pick(cues,story,duration,seed):
    pool=[]
    for a,b,line in cues:
        if a<.4 or a>duration-1.7:continue
        scores=[sum(1 for w in keys.split() if w in line) for keys in WORDS]
        if not max(scores):continue
        k=max(range(10),key=lambda j:(scores[j],j))
        if 'القمر' in story and k in (4,8):k=6
        if 'كان سالم يركض' in story:
            if 'جدول' in line:k=2
            elif 'تشرق' in line:k=4
            elif 'قمة' in line or 'القم' in line:k=0
            else:continue
        pool.append((max(scores),a,k))
    chosen=[]
    for score,a,k in sorted(pool,key=lambda x:(-x[0],x[1])):
        if any(abs(a-e[0])<5 or k==e[2]//100%10 for e in chosen):continue
        digest=hashlib.sha256(f'{seed}|{story}|{k}|{a}'.encode()).digest()
        chosen.append((a,a+1.5,shot_id(k,int.from_bytes(digest[:4],"big"))))
        if len(chosen)==3:break
    if not chosen:
        k=6 if 'القمر' in story else 8 if 'ليل' in story else 0
        a=next((a for a,b,line in cues if duration*.4<a<duration*.72),duration*.55)
        chosen=[(a,a+1.5,shot_id(k,int(hashlib.sha256((str(seed)+story).encode()).hexdigest(),16)))]
    return sorted(chosen)

def blend(a,b,f):return tuple(round(x*(1-f)+y*f) for x,y in zip(a,b))
def field(r,w,h,cols,rows):
    return np.asarray(Image.fromarray(r.integers(0,256,(rows,cols),dtype='uint8')).resize((w,h),Image.Resampling.BICUBIC),dtype='f')/255-.5

class Shot:
    def __init__(self,i,w):
        self.info=spec(i)
        seed=self.info['seed']
        self.r=random.Random(seed)
        r=self.r
        nr=np.random.default_rng(seed)
        self.w=w
        self.h=h=w*16//9
        self.kind=k=i//100%10
        self.layers=[]
        self.sign=(-1,1,1,-1,1)[i%5]
        self.mode=i%5
        self.scale=1.18
        m=int(1.30*w)
        self.m=m
        self.horizon=hz=int(h*r.uniform(.48,.63))
        dark=k>=5
        a,b=r.choice([((4,9,29),(74,103,139)),((7,16,37),(106,106,157)),((9,17,32),(50,107,119))] if dark else
                     [((20,48,72),(255,183,116)),((28,47,73),(247,158,118)),((27,69,91),(255,207,151))])
        if k==3:a,b=(44,56,77),(255,167,94)
        self.warm=warm=(255,212,140) if not dark else (175,209,253)
        x0=int(m*.5+w*r.uniform(-.23,.23))
        y0=int(hz-w*(r.uniform(.24,.52) if dark else r.uniform(.09,.30)))
        self.x0,self.y0=x0,y0
        y,x=np.ogrid[:h,:m]
        f=np.minimum(1,(y/hz)**1.55)
        radius=np.hypot(x-x0,y-y0)/w
        aura=np.exp(-radius*4)*(.54 if not dark else .22)+np.exp(-radius*14)*.36
        clouds=sum(field(nr,m,h,q,3*q)*amp for q,amp in [(4,1),(9,.45),(25,.25),(61,.12)])
        if k>=6:clouds*=.35
        lum=np.clip(clouds+.05,0,.75)*np.exp(-((y/hz-.55)*2)**2)
        sky=np.stack([a[j]+(b[j]-a[j])*f+warm[j]*(aura+lum*.37) for j in range(3)],axis=-1)
        self.sky=Image.fromarray(sky.clip(0,255).astype('uint8'))
        d=ImageDraw.Draw(self.sky)
        if dark:
            for n in range(440):
                xx,yy=r.randrange(m),r.randrange(hz)
                d.point((xx,yy),blend(a,warm,r.uniform(.14,1)))
        if k!=8:
            rad=int(w*(r.uniform(.12,.24) if k in (6,7) else .32 if k==9 else r.uniform(.04,.085)))
            if dark:
                size=rad*2+1
                v,u=np.mgrid[-1:1:complex(size),-1:1:complex(size)]
                z=np.sqrt(np.maximum(0,1-u*u-v*v))
                phase=r.uniform(1.94,2.45) if k==7 else r.uniform(.15,.89)
                light=np.maximum(0,z*cos(phase)+u*sin(phase)*self.sign-v*.14)
                tex=sum(field(nr,size,size,q,q)*amp for q,amp in [(5,.32),(12,.21),(36,.14),(90,.1)])
                for n in range(65):
                    xx,yy=r.randrange(size),r.randrange(size)
                    rr=max(1,int(rad*.16*r.random()**3))
                    ys=slice(max(0,yy-rr),min(size,yy+rr+1));xs=slice(max(0,xx-rr),min(size,xx+rr+1))
                    dy,dx=np.ogrid[ys,xs]
                    dist=np.hypot(dx-xx,dy-yy)/rr
                    tex[ys,xs]+=np.where(dist<.82,-.12,np.where(dist<=1,.09,0))
                albedo=(light**.54)*np.clip(.92+tex,.35,1.25)
                disk=np.stack([aa+bb*albedo for aa,bb in zip((23,31,52),(223,212,188))],axis=-1)
                globe=Image.fromarray(disk.clip(0,255).astype('uint8'))
                self.sky.paste(globe,(x0-rad,y0-rad),Image.fromarray(((z>0)*255).astype('uint8')))
            else:d.ellipse((x0-rad,y0-rad,x0+rad,y0+rad),(255,254,225))
        grid=np.arange(m)/w
        for row in range(6):
            dep=row/5
            layer=Image.new('RGBA',(m,h))
            pen=ImageDraw.Draw(layer)
            ridge=np.zeros(m)
            for j in range(2 if k==3 else 8):
                ridge+=np.sin(grid*2**j*r.uniform(5,10)+r.uniform(0,7))*(.09/1.79**j)
            if not dark:ridge-=.085*np.exp(-((grid-x0/w)*5)**2)
            base=hz+w*(-.035+.146*row)
            yy=(base-w*ridge).astype(int)
            if k==2 and row>=3:
                yy=(hz+w*(.22+.09*(row-3)+.02*ridge)).astype(int)
            far=blend(b,(53,62,87),.44)
            near=(8,20,30) if k!=3 else (93,40,33)
            color=blend(far,near,dep)
            if k==3:color=blend((240,155,91),near,dep)
            if k==2 and row==3:self.water_y=int(np.mean(yy))
            if k==2 and row>3:continue
            pen.polygon([(0,h),*zip(range(m),yy.tolist()),(m,h)],color)
            if k==0 and row<3:
                for xx in range(1,m):
                    dh=int(max(0,base-yy[xx]-.025*w)*(.55+.25*sin(xx*.14)))
                    if dh:pen.line((xx,int(yy[xx]),xx,int(yy[xx])+dh),blend(color,(255,218,177),.43 if yy[xx]>yy[xx-1] else .16))
            if k==5 and row in (2,3,4):
                for xx in range(0,m,max(3,w//28)):
                    width=max(3,int(w*r.uniform(.022,.058)))
                    top=int(yy[xx]-w*r.uniform(.015,.11))
                    pen.rectangle((xx,top,xx+width,int(yy[xx]+w*.04)),color)
                    for _ in range(4):
                        X=xx+r.randrange(width);Y=top+r.randrange(width)
                        pen.rectangle((X,Y,X+w//260,Y+w//170),(251,191,104))
            if k not in (3,5,9) and row>=2:
                count=135 if k==1 else 75
                for n in range(count):
                    xx=r.randrange(m);y1=int(yy[xx])+1
                    ht=max(3,int(w*r.uniform(.014,.055)*(row-1)*(2.2 if k==1 else .72)))
                    for j in range(4):
                        bot=y1-j*ht*.18
                        dx=ht*(.19-.027*j)
                        pen.polygon([(xx-dx,bot),(xx,bot-.49*ht),(xx+dx,bot)],color)
            if row==5:layer=layer.filter(ImageFilter.GaussianBlur(.006*w))
            self.layers.append(layer)
        self.dust=[(r.random(),r.random(),r.random()) for _ in range(22)]
    def frame(self,t):
        w,h,m=self.w,self.h,self.m
        v=t-.5
        def crop(layer,z):
            pan=(self.sign if self.mode<2 else .23)*w*.185*v*z
            lift=w*.153*v*z if self.mode==4 else .015*w*v*z
            x=int((m-w)/2+pan);y=int(lift)
            if not z:y=0
            return layer.crop((x,y,x+w,y+h))
        im=crop(self.sky,0)
        for n,layer in enumerate(self.layers):
            tile=crop(layer,(n+1)/6)
            im.paste(tile,(0,0),tile)
        if self.kind==2:
            y=self.water_y
            y=min(y,h-1)
            mirror=ImageOps.flip(im.crop((0,max(0,2*y-h),w,y))).resize((w,h-y))
            im.paste(Image.blend(mirror,Image.new('RGB',mirror.size,(18,51,69)),.40),(0,y))
            pen=ImageDraw.Draw(im)
            for j in range(62):
                yy=y+int((h-y)*((j*.37+t*.045)%1))
                xx=w*(.5+.43*sin(45*j+1.2*t))
                pen.line((xx,yy,xx+w*.049,yy),blend(self.warm,(34,55,72),.56+.34*sin(j+t*6)))
        d=ImageDraw.Draw(im)
        if self.kind in (0,1,2,3,4,5):
            for j in range(5):
                xx=(.19+j*.064+.23*t)*w
                yy=self.horizon-w*(.32+.046*sin(5*j+t))
                r=w*.012
                dy=r*.82*sin(t*14+j)
                d.line([(xx-r,yy+dy),(xx,yy),(xx+r,yy+dy)],(43,46,58),max(1,w//510))
        else:
            for j,(x,y,q) in enumerate(self.dust):
                xx=x*w;yy=y*self.horizon*.66
                d.point((xx,yy),blend((28,45,72),self.warm,.54+.43*sin(j+5*t)))
        if self.mode in (2,3):
            pad=int(w*.045*(t if self.mode==2 else 1-t))
            if pad:im=im.crop((pad,2*pad,w-pad,h-pad)).resize((w,h),Image.Resampling.BILINEAR)
        return im

class Director:
    def __init__(self,cues,story,duration,seed):
        self.plan=pick(cues,story,duration,seed)
        self.active=None
        self.shot=None
        y,x=np.ogrid[-1:1:192j,-1:1:108j]
        vig=np.clip(255-18*(x*x+y*y)**1.75,0,255)
        self.mask=Image.fromarray(vig.astype('uint8')).resize((1080,1920)).convert('RGB')
        self.lut=[max(0,min(255,round((i/255)**1.07*gain+offset))) for gain,offset in [(253,4),(246,8),(233,15)] for i in range(256)]
    def insert(self,t):
        for start,end,key in self.plan:
            if start<=t<end:
                if key!=self.active:
                    self.shot=Shot(key,1080)
                    self.active=key
                return self.shot.frame((t-start)/(end-start))
        return None
    def background(self,im,dist):
        blurred=im.filter(ImageFilter.GaussianBlur(max(.55,3.8-dist*.46)))
        return blurred
    def finish(self,im):
        return ImageChops.multiply(im.point(self.lut),self.mask)
