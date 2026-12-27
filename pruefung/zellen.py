"""Erzeugt src/components/zellen.json: Zellgruppe nach Miryams Gemälde (gewichtetes Voronoi, eingezogen, geglättet)."""
import json, math, random
random.seed(11)
def clip(poly, a, b, c):  # behält a*x+b*y<=c
    out=[]
    for i,p in enumerate(poly):
        q=poly[(i+1)%len(poly)]; dp=a*p[0]+b*p[1]-c; dq=a*q[0]+b*q[1]-c
        if dp<=0: out.append(p)
        if dp*dq<0:
            t=dp/(dp-dq); out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
    return out
def inset(poly, d):
    area=sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
    if area<0: poly=poly[::-1]
    out=poly
    for i in range(len(poly)):
        (x1,y1),(x2,y2)=poly[i],poly[(i+1)%len(poly)]; L=math.hypot(x2-x1,y2-y1)
        if L<.01: continue
        nx,ny=(y2-y1)/L,-(x2-x1)/L
        out=clip(out,nx,ny,nx*x1+ny*y1-d)
        if len(out)<3: return []
    return out
def glatt(p):
    # sehr kurze Kanten zusammenfassen, dann Kantenmitten als Stützpunkte
    q=[]
    for a in p:
        if not q or math.hypot(a[0]-q[-1][0],a[1]-q[-1][1])>5: q.append(a)
    p=q
    m=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
    s=m(p[-1],p[0]); d=f"M{s[0]:.1f} {s[1]:.1f}"
    for i,a in enumerate(p):
        e=m(a,p[(i+1)%len(p)]); d+=f"Q{a[0]:.1f} {a[1]:.1f} {e[0]:.1f} {e[1]:.1f}"
    return d+"Z"
C=(300,300)
S=[(C[0],C[1]+4,1100,'balancer')]
for w,n in((-92,'kauen'),(152,'schlucken'),(28,'atmen')):
    a=math.radians(w); S.append((C[0]+168*math.cos(a),C[1]+168*math.sin(a),8200,n))
for ring,(n,r,g) in enumerate(((13,256,1500),(22,296,300))):
    for i in range(n):
        a=2*math.pi*(i+.5*ring)/n+random.uniform(-.1,.1); rr=r+random.uniform(-14,14)
        S.append((C[0]+rr*math.cos(a),C[1]+rr*math.sin(a),g*random.uniform(.3,1.7),''))
rand=[]
for k in range(72):
    a=2*math.pi*k/72; r=276+13*math.sin(3*a+.6)+9*math.sin(5*a+2)+5*math.sin(9*a)
    rand.append((C[0]+r*math.cos(a),C[1]+r*math.sin(a)))
z=[]
for i,(x,y,w,n) in enumerate(S):
    p=rand[:]
    for j,(u,v,q,_) in enumerate(S):
        if i==j: continue
        a,b=2*(u-x),2*(v-y); c=u*u+v*v-x*x-y*y+w-q
        p=clip(p,a,b,c)
        if len(p)<3: break
    if len(p)<3: continue
    p=inset(p,4.5 if n else 3.6)
    if len(p)<3: continue
    cx=sum(a for a,_ in p)/len(p); cy=sum(b for _,b in p)/len(p)
    ar=abs(sum(p[k][0]*p[(k+1)%len(p)][1]-p[(k+1)%len(p)][0]*p[k][1] for k in range(len(p))))/2
    if ar<130: continue
    o={'n':n,'d':glatt(p),'x':round(cx,1),'y':round(cy,1),'f':n or random.choice(['lime','weiss','gelb','blau','lime','mint','weiss'])}
    if (n and n!='balancer') or (not n and random.random()<.45 and ar>500):
        i2=inset(p,(16 if n else 7))
        if len(i2)>2: o['i']=glatt(i2)
    z.append(o)
json.dump({'rand':glatt(rand),'zellen':z},open('src/components/zellen.json','w'),separators=(',',':'))
print(len(z))
