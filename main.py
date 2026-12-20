#!/usr/bin/env python3
"""Deny everything: the cat on the keyboard (iteration).

Pure-Python (stdlib only) scanline rasteriser, 2x supersampled.
A grey tabby caught at night: one paw raised palm-out in denial,
"ME?" bubble, tilted halo, sweat drops, worried brows, eyes darting
to the monitor where gibberish glows and the message already says
SENT!, paper plane escaping, other paw planted on the keys and its
tail secretly pressing the glowing ENTER key. Writes /output/entry.png.
"""
import math, os, random, struct, zlib
S=2; W=H=1024; CW,CH=W*S,H*S
px=bytearray(CW*CH*3)
def C(h): return bytes((int(h[1:3],16),int(h[3:5],16),int(h[5:7],16)))
def mix(a,b,t): return bytes(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def span(y,x0,x1,col):
    y=int(y)
    if y<0 or y>=CH: return
    x0,x1=max(0,int(x0)),min(CW-1,int(x1))
    if x1<x0: return
    i=(y*CW+x0)*3; px[i:i+(x1-x0+1)*3]=col*(x1-x0+1)
def rect(x,y,w,h,col):
    for yy in range(int(y*S),int((y+h)*S)): span(yy,x*S,(x+w)*S-1,col)
def ellipse(cx,cy,rx,ry,col):
    for yy in range(int((cy-ry)*S),int((cy+ry)*S)+1):
        t=(yy/S-cy)/ry
        if abs(t)>=1: continue
        dx=rx*math.sqrt(1-t*t); span(yy,(cx-dx)*S,(cx+dx)*S,col)
def circle(cx,cy,r,col): ellipse(cx,cy,r,r,col)
def ring(cx,cy,rx,ry,w,col,a0=0,a1=360):
    steps=max(24,int(max(rx,ry)*2))
    for i in range(steps+1):
        a=math.radians(a0+(a1-a0)*i/steps)
        circle(cx+rx*math.cos(a),cy+ry*math.sin(a),w/2,col)
def poly(pts,col):
    ys=[p[1] for p in pts]
    for yy in range(int(min(ys)*S),int(max(ys)*S)+1):
        y=yy/S; xs=[]
        for i in range(len(pts)):
            x1,y1=pts[i]; x2,y2=pts[(i+1)%len(pts)]
            if (y1<=y<y2) or (y2<=y<y1): xs.append(x1+(y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0,len(xs)-1,2): span(yy,xs[i]*S,xs[i+1]*S,col)
def line(x1,y1,x2,y2,w,col):
    d=max(abs(x2-x1),abs(y2-y1)); n=max(2,int(d*2))
    for i in range(n+1): circle(x1+(x2-x1)*i/n,y1+(y2-y1)*i/n,w/2,col)
def curve(pts,w,col):
    # Catmull-Rom through pts
    p=[pts[0]]+list(pts)+[pts[-1]]
    for i in range(1,len(p)-2):
        for j in range(21):
            t=j/20; t2,t3=t*t,t*t*t
            x=0.5*((2*p[i][0])+(-p[i-1][0]+p[i+1][0])*t+(2*p[i-1][0]-5*p[i][0]+4*p[i+1][0]-p[i+2][0])*t2+(-p[i-1][0]+3*p[i][0]-3*p[i+1][0]+p[i+2][0])*t3)
            y=0.5*((2*p[i][1])+(-p[i-1][1]+p[i+1][1])*t+(2*p[i-1][1]-5*p[i][1]+4*p[i+1][1]-p[i+2][1])*t2+(-p[i-1][1]+3*p[i][1]-3*p[i+1][1]+p[i+2][1])*t3)
            circle(x,y,w/2,col)
def rrect(x,y,w,h,r,col):
    rect(x+r,y,w-2*r,h,col); rect(x,y+r,w,h-2*r,col)
    for cx,cy in [(x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)]: circle(cx,cy,r,col)
def grad(top,bot):
    for yy in range(CH):
        t=yy/CH; span(yy,0,CW-1,mix(top,bot,t))
def star(cx,cy,r,col):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*0.45
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    poly(pts,col)
def heart(cx,cy,r,col):
    circle(cx-r*0.5,cy-r*0.25,r*0.55,col); circle(cx+r*0.5,cy-r*0.25,r*0.55,col)
    poly([(cx-r,cy),(cx+r,cy),(cx,cy+r*1.25)],col)
FONT={
'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 01010 00100 00100 00100 01010 10001",
'Y':"10001 01010 00100 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
'0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
'2':"01110 10001 00001 00110 01000 10000 11111",'3':"11110 00001 00001 01110 00001 00001 11110",
'4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
'6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
'8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
'?':"01110 10001 00001 00010 00100 00000 00100",'!':"00100 00100 00100 00100 00100 00000 00100",
'.':"00000 00000 00000 00000 00000 00000 00100",'-':"00000 00000 00000 01110 00000 00000 00000",
' ': "00000 00000 00000 00000 00000 00000 00000",'*':"00000 10101 01110 10101 00000 00000 00000",
'#':"01010 01010 11111 01010 11111 01010 01010",'@':"01110 10001 10111 10101 10000 10001 01110"}
def text(x,y,s,scale,col,spacing=None):
    sp=spacing if spacing is not None else scale*1.6
    cx=x
    for ch in s.upper():
        g=FONT.get(ch,FONT[' ']).split()
        for r,row in enumerate(g):
            for c,v in enumerate(row):
                if v=='1': rect(cx+c*scale,y+r*scale,scale*0.92,scale*0.92,col)
        cx+=5*scale+sp
    return cx
def textw(s,scale,spacing=None):
    sp=spacing if spacing is not None else scale*1.6
    return len(s)*(5*scale+sp)-sp
def save(path="/output/entry.png"):
    out=bytearray()
    for y in range(H):
        out.append(0)
        for x in range(W):
            r=g=b=0
            for dy in range(S):
                base=((y*S+dy)*CW+x*S)*3
                for dx in range(S):
                    i=base+dx*3; r+=px[i]; g+=px[i+1]; b+=px[i+2]
            n=S*S; out+=bytes((r//n,g//n,b//n))
    def chunk(t,d):
        c=struct.pack(">I",len(d))+t+d
        return c+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(bytes(out),9))+chunk(b"IEND",b"")
    try:
        os.makedirs(os.path.dirname(path) or ".",exist_ok=True); open(path,"wb").write(png)
    except OSError:
        os.makedirs("output",exist_ok=True); open("output/entry.png","wb").write(png); path="output/entry.png"
    print(len(png),path)
    return png
INK=C("#232038"); NAVY=C("#141b3d"); TEALD=C("#1d3a5f")
GREY=C("#93a7bd"); GREY_D=C("#647b96"); GREY_DD=C("#46586e"); CREAM=C("#fff3df")
PINK=C("#ff9eb5"); PINK_D=C("#e56b8c"); GOLD=C("#ffc93c"); RED=C("#e23b3b")
WHITE=C("#ffffff"); BLACK=C("#1a1a26")
random.seed(7)
grad(C("#101736"),C("#2a4a73"))
# wall stars / dots
for _ in range(70):
    circle(random.uniform(0,1024),random.uniform(0,760),random.uniform(1.5,3.5),C("#5f7fae"))
# spotlight cone from top-left (caught!)
poly([(60,0),(330,0),(900,820),(250,820)],mix(C("#101736"),C("#ffe9a8"),0.13))
# ---- monitor ----
rrect(36,44,620,452,26,INK); rrect(52,60,588,420,16,C("#0b2a4a"))
# screen glow gradient bands
for i in range(20):
    rect(52,60+i*21,588,21,mix(C("#0d3560"),C("#0a1f3d"),i/19))
# gibberish lines
lines=[("ASDFGHJKL QWERTY",C("#7CFC9B")),("ZXCVBNM ASDFGH",C("#4dd8ff")),("QWERTYUIOP ZXCV",C("#ffd93c")),("ASDF ASDF ASDF",C("#ff8fc7"))]
for i,(s,col) in enumerate(lines):
    text(78,92+i*62,s,7.2,col,spacing=7)
# paper plane escaping the screen
for i in range(6): circle(300-i*34,352-i*16,5,GOLD)
poly([(96,300),(210,258),(150,344),(132,316)],WHITE)
poly([(150,344),(210,258),(168,330)],C("#ffd9e2"))
line(96,300,210,258,6,INK); line(210,258,150,344,6,INK); line(150,344,132,316,6,INK); line(132,316,96,300,6,INK)
text(80,372,"SENT!",9,RED,spacing=7)
# monitor stand
poly([(300,496),(392,496),(420,560),(272,560)],INK)
# desk
rect(0,792,1024,232,C("#7a4a2b")); rect(0,792,1024,18,C("#96603a"))
# ---- cat body ----
ellipse(668,806,300,210,GREY_D)            # body shadow mass
ellipse(648,786,292,204,GREY)
ellipse(648,838,190,130,CREAM)             # belly
# tail curling to ENTER key (draw before keyboard top edge? after desk, before keys)
curve([(920,700),(1010,760),(985,880),(880,918)],54,GREY_D)
curve([(920,700),(1010,760),(985,880),(880,918)],40,GREY)
for t in (0.25,0.5,0.75):
    pass
# tail stripes
for (x,y) in [(968,742),(992,812),(950,878)]:
    line(x-16,y-20,x+16,y+20,15,GREY_DD)
# ---- raised denial paw (foreground left) ----
curve([(470,760),(400,700),(330,640)],86,GREY_D)
curve([(470,760),(400,700),(330,640)],68,GREY)
ellipse(300,606,104,116,CREAM)
ring(300,606,104,116,9,INK)
# toe beans
for (x,y,r) in [(238,528,24),(292,506,27),(348,522,24)]:
    ellipse(x,y,r,r*1.25,PINK); ring(x,y,r,r*1.25,6,INK)
ellipse(300,636,52,42,PINK); ring(300,636,52,42,6,INK)
# motion arcs by paw (waving no-no)
ring(300,606,150,158,10,GOLD,150,215); ring(300,606,178,188,10,GOLD,155,210)
# ---- head ----
# ears (airplane, flattened sideways)
poly([(430,330),(300,250),(392,470)],GREY_D); poly([(428,336),(338,282),(398,438)],PINK)
poly([(856,330),(986,250),(894,470)],GREY_D); poly([(858,336),(948,282),(888,438)],PINK)
ellipse(643,452,272,238,GREY)
ring(643,452,272,238,10,INK)
# head shading + stripes
ellipse(560,330,180,105,mix(GREY,WHITE,0.18))
for x in (548,643,738):
    line(x,232,x+(x-643)//6,300,20,GREY_DD)
for (x1,y1,x2,y2) in [(420,430,486,452),(424,500,492,496),(866,430,800,452),(862,500,794,496)]:
    line(x1,y1,x2,y2,16,GREY_DD)
# tilted halo with innocent sparkles
ring(648,172,112,32,17,C("#c9852a")); ring(648,168,112,32,13,GOLD)
star(512,150,17,GOLD); star(788,196,13,GOLD); star(560,108,11,WHITE)
# muzzle
ellipse(643,574,150,98,CREAM)
# eyes huge, darting left toward screen
for cx in (536,750):
    ellipse(cx,448,76,88,WHITE); ring(cx,448,76,88,9,INK)
    circle(cx-34,428,34,BLACK); circle(cx-46,414,12,WHITE)
# worried brows (inner ends up)
line(478,392,580,352,14,INK); line(808,392,706,352,14,INK)
# nose + whistling mouth
poly([(616,540),(670,540),(643,572)],PINK_D); ring(643,552,28,20,5,INK)
circle(643,612,21,C("#8c4a3a")); ring(643,612,21,21,7,INK)
curve([(700,600),(742,584),(772,596)],7,INK)   # whistle notes path
text(782,540,"~",10,GOLD)
circle(828,648,14,GOLD); rect(839,596,7,54,GOLD)
circle(884,612,12,GOLD); rect(893,564,6,50,GOLD)
# whiskers
for (x1,y1,x2,y2) in [(520,560,392,532),(522,596,398,606),(766,560,894,532),(764,596,888,606)]:
    line(x1,y1,x2,y2,6,INK)
# sweat drops
for (x,y,r) in [(408,392,20),(880,392,20),(452,300,15)]:
    poly([(x,y-r*1.7),(x-r,y+r*0.4),(x+r,y+r*0.4)],C("#7fd4ff")); circle(x,y+r*0.35,r,C("#7fd4ff"))
# blush
ellipse(468,540,42,24,mix(GREY,PINK,0.55)); ellipse(818,540,42,24,mix(GREY,PINK,0.55))
ring(643,690,190,52,26,RED,15,165); circle(643,748,27,GOLD); ring(643,748,27,27,6,C("#c9852a")); line(626,756,660,756,6,C("#c9852a"))
# ME? bubble
ellipse(872,122,124,74,WHITE); ring(872,122,124,74,8,INK)
poly([(800,172),(848,196),(818,134)],WHITE)
text(872-textw("ME?",10)/2,90,"ME?",10,INK,spacing=6)
# ---- keyboard ----
poly([(24,1024),(90,806),(934,806),(1000,1024)],C("#39415e"))
poly([(44,1010),(104,826),(920,826),(980,1010)],C("#4a5478"))
rows=["QWERTYUIOP","ASDFGHJKL","ZXCVBNM"]
for ri,row in enumerate(rows):
    y=842+ri*56; x0=150-ri*8
    for ci,ch in enumerate(row):
        x=x0+ci*74
        if x>800 and ri==2: continue
        rrect(x,y,64,46,9,C("#e8ecf6")); rrect(x,y,64,14,7,WHITE)
        text(x+22,y+11,ch,4.6,INK)
# spacebar
rrect(300,1002-44,330,40,10,C("#e8ecf6"))
# ENTER key glowing red under tail tip
rrect(806,896,168,64,12,RED); rrect(806,896,168,18,9,C("#ff7b7b"))
text(806+84-textw("ENTER",5.4)/2,916,"ENTER",5.4,WHITE,spacing=4)
for a in (200,240,280,320):
    x=890+96*math.cos(math.radians(a)); y=900+58*math.sin(math.radians(a))
    line(x,y,x+(x-890)*0.35,y+(y-900)*0.35-14,8,GOLD)
# planted paw on keys
ellipse(668,880,96,56,GREY); ring(668,880,96,56,9,INK)
for dx in (-54,0,54):
    ellipse(668+dx,916,27,20,CREAM); ring(668+dx,916,27,20,6,INK)

# tail tip pressing ENTER
ellipse(928,902,46,36,GREY); ring(928,902,46,36,8,INK)
line(906,880,928,914,13,GREY_DD); line(940,878,954,908,13,GREY_DD)
# tipped coffee mug + spill
ellipse(158,910,110,17,C("#5a3420"))
rrect(96,826,92,72,14,C("#2a9d8f")); ellipse(142,826,46,16,C("#5a3420"))
ring(196,862,26,26,11,C("#2a9d8f"),-70,80)
curve([(150,928),(230,948),(300,940)],13,C("#5a3420"))
circle(318,936,9,C("#5a3420")); circle(96,934,7,C("#5a3420"))
# paw prints in coffee
for (x,y) in [(262,966),(330,982)]:
    ellipse(x,y,17,13,C("#5a3420"))
    for dx in (-16,0,16): circle(x+dx,y-16,7,C("#5a3420"))
if __name__=="__main__":
    save()
