from vertical import *
from world import CAST,episode,indices
import json
def bot(d,x,y,t,v):
    y+=10*sin(4*t)
    ln(d,[(x,y-56),(x+12,y-87)],GOLD,6)
    oval(d,x+12,y-87,8,8,RED)
    box(d,x,y+72,40,38,'#426887',19)
    for k in (-1,1):
        box(d,x+60*k,y,12,22,GOLD,9)
        oval(d,x+k*55,y+70+18*k*sin(5*t),13,18,WHITE)
    box(d,x,y,60,54,'#91abc6',27);box(d,x,y-6,59,50,WHITE,27)
    box(d,x,y,50,38,INK,18)
    for k in (-1,1):oval(d,x+21*k,y-9,6,2 if t%2<.12 else 11,CYAN)
    for j in range(5):box(d,x+9*(j-2),y+18,3,2+v*(4+4*sin(j+20*t)),GOLD)
    poly(d,[(x+5,y+44),(x-14,y+74),(x,y+74),(x-6,y+93),(x+15,y+65),(x+2,y+65)],GOLD)
    oval(d,x,y+122,18,6+4*sin(t*10),CYAN)
def cat(d,x,y,t):
    col='#f79849'
    pts=[(x-29-51*sin(j/12),y-32-j+10*sin(t*4+j/15)) for j in range(26)]
    ln(d,pts,col,14)
    oval(d,x,y-38,39,44,col)
    y-=93+4*sin(t*4)
    for k in (-1,1):
        poly(d,[(x+k*48,y-3),(x+k*45,y-60),(x+k*7,y-29)],col)
    oval(d,x,y,52,43,col)
    for k in (-1,1):
        oval(d,x+k*22,y,6,1 if t%3<.16 else 10,INK)
        oval(d,x+k*9,y+16,12,9,WHITE)
        for j in (-1,1):ln(d,[(x+24*k,y+15),(x+60*k,y+16+j*6)],INK,2)
    oval(d,x,y+10,6,4,INK)
def render(day):
    cues,D,speed,pcm,mp=read(day)
    starts=[a/speed for a in json.loads(Path('scenes.json').read_text())]+[D]
    k,c,m=indices(day)
    title,parts=episode(day)
    worlds=['office','study','station','town','space','stone','theatre','shop']
    loc=['space','study','farm','home','track','space','sea','snow','shore','office'][k]
    backs=[background(12,worlds[m] if j in (2,3) else loc,j) for j in range(7)]
    def frame(idx):
        t=idx/FPS;j=max([0]+[n for n,a in enumerate(starts[:-1]) if a<=t])
        u=clip((t-starts[j])/(starts[j+1]-starts[j]))
        im=backs[j].copy();d=ImageDraw.Draw(im)
        who=parts[j][0]
        pos=int(t*speed*8000);v=min(1,float(np.abs(pcm[pos:pos+400]).sum())/18)
        if j in (2,3):
            actor(im,7 if j==2 else 19,t,142,710,161,1,0,.15,v,.8)
            cat(d,391,682,t)
            x=373+23*sin(2*t);y=383+20*cos(2*t)
            box(d,x,y,88,70,INK,18);box(d,x,y,82,64,'#224760',16)
            if c==0:
                oval(d,x-33,y,26,26,CYAN);oval(d,x-33,y,13,13,INK)
                ln(d,[(x-12,y),(x+50,y),(x+50,y+23)],CYAN,13)
                box(d,x+25,y+9,6,12,CYAN)
            else:
                from world import CLUES
                txt(im,x,y,CLUES[c][0],24,145,GOLD)
            if j==3:txt(im,373,495,'تم الاتصال',22,170,CYAN,2)
        else:
            for n in range(10):
                a=n*2.4+t*.5
                oval(d,270+235*sin(a),431+193*cos(a*2),3,3,GOLD)
            if k==0:
                box(d,149,692,99,23,'#536792',21);box(d,149,681,96,21,WHITE,20)
            if k in (1,4,5,9):
                oval(d,264,340,74,74,INK);oval(d,264,340,69,69,'#324968')
                if k==1:
                    for a in range(12):oval(d,264+58*sin(a*pi/6),340+58*cos(a*pi/6),3,3,GOLD)
                    ln(d,[(264,340),(264+51*sin(t),340-51*cos(t))],WHITE,4)
                elif k==5:
                    oval(d,264,340,53,53,GOLD)
                    for a in range(6):oval(d,264+34*sin(a),340+34*cos(a),9,9,RED)
                else:txt(im,264,339,'× ٢',30,100,CYAN)
            if k==2:oval(d,261,636+5*sin(18*t),46,61,WHITE)
            if k==3:box(d,147,678-130*(1-ease(u))*(j==0),109,17,RED)
            if k==8 or j==6:cat(d,269,715,t)
            lift=0
            if k in (0,3,5):
                lift=(145+20*sin(t*3))*(ease(u*3) if j==0 else 1 if j==1 else 1-ease(u) if j==4 else 0)
            actor(im,12,t,139+15*sin(t*2),675-lift,126 if lift else 145,1,-1 if j==0 else 1,.4 if j==0 else .08,v if who==0 else 0,.55+.43*sin(t*4))
            bot(d,390,437+42*sin(t*1.7),t,v if who==1 else 0)
        box(d,270,114,226,62,INK,25)
        txt(im,270,88,'عالم سالم   •   '+str(day),22,348,GOLD)
        txt(im,270,136,title.split(' | ')[0],29,420,WHITE)
        box(d,270,766,235,50,INK,18)
        txt(im,270,738,CAST[who],20,260,CYAN)
        line=next((line for a,b,line in cues if a<=t<=b+.07),'')
        txt(im,270,781,line,32,435,WHITE,1)
        txt(im,270,851,'تابعنا للمغامرة الجاية' if j==6 else 'R E A V E N   /   M E D I A',17,360,GOLD,1)
        return im
    return D,mp,speed,frame
def make(day):encode(day,render)
if __name__=='__main__':make(1)
