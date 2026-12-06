# Tiny checkers (MIT): negamax+TT, deterministic.
import json,os,sys,urllib.request as U,urllib.error as E
V=os.environ.get("MAKEFUN_ENV_URL") or sys.exit(1)
ST=[];JU=[];MIR=[]
for q in range(32):
 r=q//4;f=(q%4)*2+r%2;s=[];j=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  r1,f1=r+dr,f+df;s.append(r1*4+f1//2 if 0<=r1<8 and 0<=f1<8 else -1)
  r2,f2=r+2*dr,f+2*df;j.append(r2*4+f2//2 if 0<=r2<8 and 0<=f2<8 else -1)
 ST+=s,;JU+=j,;MIR+=(7-r)*4+f//2,
D=lambda p:(0,1,2,3)if p.isupper()else(0,1)if p=="b"else(2,3)
def cp(b,q,p,pth,out):
 a=0
 for d in D(p):
  l=JU[q][d]
  if l<0 or b[l]!=".":continue
  m=ST[q][d];t=b[m]
  if t=="." or t.lower()==p.lower():continue
  a=1;b[m]=".";pth.append(l)
  if(p=="b" and l>=28)or(p=="w" and l<4):out.append(tuple(pth))
  else:cp(b,l,p,pth,out)
  pth.pop();b[m]=t
 if not a and len(pth)>1:out.append(tuple(pth))
def mv(b,sd):
 cs=[];qs=[]
 for q in range(32):
  p=b[q]
  if p=="." or p.lower()!=sd:continue
  b[q]=".";cp(b,q,p,[q],cs);b[q]=p
  for d in D(p):
   t=ST[q][d]
   if t>=0 and b[t]==".":qs.append((q,t))
 return cs if cs else qs
def ap(b,m):
 b=b[:];p=b[m[0]];b[m[0]]="."
 for i in range(len(m)-1):
  a,c=m[i],m[i+1]
  if abs(c//4-a//4)==2:
   mr=(a//4+c//4)//2;mf=((a%4)*2+(a//4)%2+(c%4)*2+(c//4)%2)//2;b[mr*4+mf//2]="."
 p="B"if p=="b"and m[-1]>=28 else"W"if p=="w"and m[-1]<4 else p
 b[m[-1]]=p;return b
MP=bytes.fromhex("6c6a644f5b527376866d6f50946e805f8f7a75746c865b8b888b787b87878787")
KP=bytes.fromhex("63616564666764665e6d6668636a6667694f50685e5f5b616847555e4a32214e")
def ev(b,sd):
 s=0
 for q,ch in enumerate(b):
  if ch=="b":s+=MP[q]
  elif ch=="B":s+=KP[q]+200
  elif ch=="w":s-=MP[MIR[q]]
  elif ch=="W":s-=KP[MIR[q]]+200
 return s if sd=="b" else -s
MATE=99999;INF=10**9;TT={};KILL={};ND=[0];BUD=15000
class A(Exception):pass
iscap=lambda m:abs(m[1]//4-m[0]//4)==2
def order(ms,ply,ttm):
 k1,k2=KILL.get(ply,(0,0))
 def k(m):
  s=(999999 if m==ttm else 0)+(5000+(len(m)-1)*100 if iscap(m) else 0)
  return-(s+(900 if m==k1 else 800 if m==k2 else 0))
 ms.sort(key=k)
def qs(b,sd,ply,a,be):
 ND[0]+=1
 if ND[0]>BUD:raise A
 ms=mv(b,sd)
 if not ms:return-MATE+ply
 if not iscap(ms[0])or ply>40:return ev(b,sd)
 order(ms,ply,None);bs=-INF;o="bw"[sd=="b"]
 for m in ms:
  v=-qs(ap(b,m),o,ply+1,-be,-a)
  if v>bs:bs=v
  if bs>a:a=bs
  if a>=be:break
 return bs
def sc(b,sd,d,ply,a,be):
 ND[0]+=1
 if ND[0]>BUD:raise A
 if d<=0:return qs(b,sd,ply,a,be)
 key="".join(b)+sd;a0=a;ttm=None;e=TT.get(key)
 if e is not None:
  ed,evv,fl,ttm=e
  if ed>=d:
   v=evv-(ply if evv>MATE-1000 else -ply if evv<-(MATE-1000)else 0)
   if fl==0:return v
   if fl==1:a=max(a,v)
   else:be=min(be,v)
   if a>=be:return v
 ms=mv(b,sd)
 if not ms:return-MATE+ply
 order(ms,ply,ttm);o="bw"[sd=="b"];bs=-INF
 for i,m in enumerate(ms):
  if i==0:v=-sc(ap(b,m),o,d-1,ply+1,-be,-a)
  else:
   v=-sc(ap(b,m),o,d-1,ply+1,-a-1,-a)
   if a<v<be:v=-sc(ap(b,m),o,d-1,ply+1,-be,-a)
  if v>bs:bs,bm=v,m
  if bs>a:a=bs
  if a>=be:
   if not iscap(m):
    k1,k2=KILL.get(ply,(0,0))
    if k1!=m:KILL[ply]=(m,k1)
   break
 fl=0 if a0<bs<be else 2 if bs<=a0 else 1
 TT[key]=(d,bs+(ply if bs>MATE-1000 else -ply if bs<-(MATE-1000)else 0),fl,bm)
 return bs
sq=lambda n:(int(n[1])-1)*4+(ord(n[0])-97)//2
def ch(pos,legal):
 ps=pos.split();b=list(ps[0]);sd=ps[1]
 if len(legal)==1:return legal[0]
 TT.clear();KILL.clear();ND[0]=0;o="bw"[sd=="b"]
 cand=[(t,tuple(sq(t[i:i+2])for i in range(0,len(t),2)))for t in legal]
 best=legal[0];scores={}
 try:
  for depth in range(1,21):
   cur={};a=-INF;cand.sort(key=lambda c:-scores.get(c[0],0))
   for t,m in cand:
    v=-sc(ap(b,m),o,depth-1,1,-INF,-a);cur[t]=v
    if v>a:a,best=v,t
   scores=cur
   if ND[0]*3>BUD*2:break
 except A:pass
 return best
H={"content-type":"application/json"}
def post(p,body):
 q=U.Request(V+p,data=json.dumps(body).encode(),headers=H)
 try:
  with U.urlopen(q)as r:return json.load(r)
 except E.HTTPError as e:sys.exit(p)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":ch(g["position"],g["legal_moves"])})
