# Our staff concepts, 32x32. u runs along the shaft (0 bottom-left, ~40 top-right), v across it.
from PIL import Image
import math
def H(s): return tuple(int(s[i:i+2],16) for i in (0,2,4))+(255,)
R=math.sqrt(.5)
def make(layers, path):
    px={}
    for y in range(32):
        for x in range(32):
            X,Y=x+.5-2.5, 29.5-y-.5
            u=(X+Y)*R; v=(Y-X)*R          # v>0 = upper-left side
            for f,cols in layers:
                t=f(u,v)
                if t is not None:
                    i=min(len(cols)-1,max(0,int(t*len(cols))))
                    px[x,y]=H(cols[i])
    im=Image.new('RGBA',(32,32))
    for (x,y),c in px.items(): im.putpixel((x,y),c)
    for (x,y),c in px.items():
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            n=(x+dx,y+dy)
            if 0<=n[0]<32 and 0<=n[1]<32 and n not in px:
                im.putpixel(n,tuple(int(k*.28) for k in c[:3])+(255,))
    im.save(path)
# shapes return shade 0..1 (dark..light) or None
def rod(a,b,w=1.0,tw=0,k=5):
    def f(u,v):
        off=tw*math.sin(u*.8)
        if a<=u<=b and abs(v-off)<=w: return .5+(v-off)/(2*w)*.6+(.3 if int(u/k)%2 else -.1)
    return f
def disc(cu,cv,r):
    def f(u,v):
        d=math.hypot(u-cu,v-cv)
        if d<=r: return 1-math.hypot(u-cu-r*.3,v-cv-r*.35)/(r*1.6)
    return f
def diamond(cu,cv,lu,lv):
    def f(u,v):
        if abs(u-cu)/lu+abs(v-cv)/lv<=1: return .55+(v-cv)/lv*.45+(u-cu)/lu*.2
    return f
def ring(cu,cv,r,w,a0=-180,a1=180,taper=0):
    def f(u,v):
        d=math.hypot(u-cu,v-cv); a=math.degrees(math.atan2(v-cv,u-cu))
        for aa in (a,a+360,a-360):
            if a0<=aa<=a1:
                ww=w*(1-taper*(aa-a0)/(a1-a0))
                if abs(d-r)<=ww: return .5+(d-r)/(2*ww)*.7+.2
    return f
def seg(p,q,w0,w1=None):
    w1=w0 if w1 is None else w1
    def f(u,v):
        du,dv=q[0]-p[0],q[1]-p[1]; L=du*du+dv*dv
        t=max(0,min(1,((u-p[0])*du+(v-p[1])*dv)/L))
        d=math.hypot(u-p[0]-t*du,v-p[1]-t*dv)
        if d<=w0+(w1-w0)*t: return .25+.7*t
    return f
def both(fn): return [fn(1),fn(-1)]

def leviathan():   # water: curling wave around a pearl
    sea=['0b3a6e','1366a8','1f9bd0','5fd6e8','d8fbff']
    return [(rod(0,27,1.0),['17355c','24517f','3b78a6','7fb8d4']),
            (disc(1.5,0,2.0),sea),
            (ring(32,0,6.2,1.7,-110,170,.75),sea),
            (disc(32,0,2.8),['7aa7c9','b7e3f2','ffffff']),
            (seg((27,-1),(24,-5),1.3,.4),sea),(seg((28,2),(27,6),1.0,.3),sea)]
def abyss():       # water: deep-sea trident with a pearl
    gold=['6b4a12','a9791d','e0b13a','fbe27a']; teal=['08484a','0f7f78','2cc4ae','a6fff0']
    L=[(rod(0,28,1.0),['101c30','1b2f4a','2c4a6e','416a92']),(disc(1.5,0,1.8),gold),
       (seg((30,0),(40,0),1.2,.3),teal),(seg((27,0),(30,0),1.8),gold)]
    for s in (1,-1):
        L+=[(seg((29,0),(31,5*s),1.3),gold),(seg((31,5*s),(38,5*s),1.2,.3),teal),(seg((34,5*s),(32,7.5*s),.7,.3),teal)]
    L+=[(disc(29,0,2.6),['2a6fd6','63b8ff','e8faff'])]
    return L
def stormwing():   # wind: white wings and a floating swirl
    feather=['7d93ad','a9c2d8','d5e8f4','ffffff']; sky=['3f9fb8','6fd8dc','b4fff2','f4fffd']
    L=[(rod(0,27,.9),['5c6b85','8796b0','b8c6da','e8f0fa']),(disc(1.5,0,1.8),sky)]
    for s in (1,-1):
        L+=[(seg((27,1*s),(37,7*s),1.0,.2),feather),(seg((25,1*s),(31.5,9*s),1.0,.2),feather),(seg((22.5,1*s),(25,8*s),.9,.2),feather)]
    L+=[(ring(33,0,3.6,1.0,-60,250,.6),sky),(disc(33,0,1.7),['9ff5e8','ffffff'])]
    return L
def worldroot():   # earth: stone claw holding amber
    stone=['3b302a','5a4a3e','7d6a58','a8927a']; amber=['8a3d05','d9760a','ffb020','fff0a8']; moss=['2f5a1c','4f8a2a','86c043']
    L=[(rod(0,27,1.2,.35),['2c1d14','4a3222','6e4c31','96704a']),(diamond(1.5,0,2.6,2.2),amber),(diamond(27,0,2.5,4.5),stone)]
    for s in (1,-1):
        L+=[(seg((27,3*s),(32,6.5*s),2.0,1.6),stone),(seg((32,6.5*s),(37,3.5*s),1.6,.4),stone),(disc(29,4.8*s,1.1),moss)]
    L+=[(diamond(33,0,7,3.6),amber),(diamond(25,0,1.6,1.6),['55c77a','c8ffd8'])]
    return L
def heartbloom():  # nature: branch crook with a blossom and leaves
    wood=['33200f','57391a','7d5628','a87d40']; leaf=['1d5c2a','2f8f3a','63c247','bdf07a']; petal=['a5245c','e0498a','ff8fbc','ffe0ee']
    L=[(rod(0,28,1.0,.5),wood),(diamond(1.5,0,2.2,1.8),leaf),
       (ring(31.5,1,6,1.5,-150,100,.6),wood),
       (diamond(21,-3.2,3.2,1.6),leaf),(diamond(26,4,1.8,2.8),leaf),(diamond(37,-5,2.8,1.8),leaf)]
    for k in range(5):
        a=math.radians(k*72+18); L.append((disc(31.5+3*math.cos(a),1+3*math.sin(a),1.9),petal))
    L.append((disc(31.5,1,1.6),['d9a400','ffdb3a','fff8c0']))
    return L
for n,f in [('leviathan',leviathan),('abyss',abyss),('stormwing',stormwing),('worldroot',worldroot),('heartbloom',heartbloom)]:
    make(f(),n+'.png')
