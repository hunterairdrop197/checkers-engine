import os,json,time
try:
 import urllib.request as U
except Exception:U=None
R=[i//4 for i in range(32)];C=[2*(i%4)+(1 if i//4%2==0 else 0) for i in range(32)]
D=[(-1,-1),(-1,1),(1,-1),(1,1)];A=[[-1]*4 for _ in range(32)];J=[[-1]*4 for _ in range(32)];M=[[-1]*32 for _ in range(32)]
for i in range(32):
 r,c=R[i],C[i]
 for d,(dr,dc) in enumerate(D):
  r2,c2=r+dr,c+dc
  if 0<=r2<8 and 0<=c2<8:
   A[i][d]=r2*4+c2//2;r3,c3=r+2*dr,c+2*dc
   if 0<=r3<8 and 0<=c3<8:
    j=r3*4+c3//2;J[i][d]=j;M[i][j]=r2*4+c2//2
def ds(p):return(0,1,2,3)if abs(p)==2 else((0,1)if p>0 else(2,3))
def cap(b,s,sd,pa,tk,out):
 p=b[pa[0]];mv=False
 for d in ds(p):
  m=A[s][d];l=J[s][d]
  if m>=0 and l>=0 and b[m]*sd<0 and b[l]==0 and m not in tk and l not in pa:
   mv=True;tk.add(m);pa.append(l)
   if abs(p)==1 and R[l]==(0 if sd>0 else 7):out.append(pa[:])
   else:cap(b,l,sd,pa,tk,out)
   pa.pop();tk.remove(m)
 if not mv and len(pa)>1:out.append(pa[:])
def gen(b,s):
 out=[]
 for i,p in enumerate(b):
  if p*s>0:cap(b,i,s,[i],set(),out)
 if out:return out
 for i,p in enumerate(b):
  if p*s>0:
   for d in ds(p):
    j=A[i][d]
    if j>=0 and b[j]==0:out.append([i,j])
 return out
def apply(b,mv):
 p=b[mv[0]];b[mv[0]]=0;cs=[]
 for a,c in zip(mv,mv[1:]):
  m=M[a][c]
  if b[m]:cs.append((m,b[m]));b[m]=0
 q=p
 if p==1 and R[mv[-1]]==0:q=2
 if p==-1 and R[mv[-1]]==7:q=-2
 b[mv[-1]]=q
 return(mv[0],mv[-1],p,cs)
def undo(b,u):
 f,t,p,cs=u;b[t]=0;b[f]=p
 for m,pp in cs:b[m]=pp
def ev(b,s):
 t=0
 for i,p in enumerate(b):
  if p:
   v=100 if abs(p)==1 else 320
   if abs(p)==1:
    v+=(7-R[i])*7 if p>0 else R[i]*7
    if R[i]==(7 if p>0 else 0):v+=6
   for d in ds(p):
    j=A[i][d]
    if j>=0 and b[j]==0:v+=4+8*(abs(p)==2)
   t+=v if p>0 else -v
 return t*s
N=[0];BUDGET=30000;TT={}
class AB(Exception):pass
def search(b,s,d,al,be,pl):
 N[0]+=1
 if N[0]>BUDGET:raise AB
 if d==0:return ev(b,s)
 k=bytes([x+2 for x in b]);e=TT.get((k,s))
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=al:return e[1]
 ms=gen(b,s)
 if not ms:return -99999+pl
 if e and e[3] in ms:ms.remove(e[3]);ms.insert(0,e[3])
 bs=-10**9;bm=ms[0];fl=2
 for mv in ms:
  u=apply(b,mv)
  try:v=-search(b,-s,d-1,-be,-al,pl+1)
  finally:undo(b,u)
  if v>bs:bs=v;bm=mv
  if bs>al:al=bs;fl=0
  if al>=be:fl=1;break
 TT[(k,s)]=(d,bs,fl,bm)
 return bs
def bestmove(b,s):
 N[0]=0;TT.clear();ms=gen(b,s)
 if not ms:return None
 if len(ms)==1:return ms[0]
 best=ms[0]
 try:
  for d in range(1,64):
   bv=-10**9;bm=best;al=-10**9
   for mv in ms:
    u=apply(b,mv)
    try:v=-search(b,-s,d-1,-10**9,-al,1)
    finally:undo(b,u)
    if v>bv:bv=v;bm=mv
    if v>al:al=v
   best=bm;ms.remove(bm);ms.insert(0,bm)
 except AB:pass
 return best
def nm(i):return chr(97+C[i])+str(8-R[i])
def mvstr(mv):return ''.join(nm(i) for i in mv)
def start():
 b=[0]*32
 for i in range(12):b[i]=-1
 for i in range(20,32):b[i]=1
 return b
P={'w':1,'W':2,'b':-1,'B':-2}
def http(url,m=None):
 try:
  q=U.Request(url,data=json.dumps({'move':m}).encode() if m else None,headers={'Content-Type':'application/json'}if m else{},method='POST'if m else'GET')
  with U.urlopen(q,timeout=10) as r:return json.loads(r.read())
 except Exception:return{}
def run_env(url):
 b=start();sd=1;me=None;ex=None;sl=time.sleep
 while True:
  st=http(url)
  if not st or'board'not in st:sl(1);continue
  s=st['board'];nb=[0]*32
  if len(s)==64:
   for r in range(8):
    for c in range(8):
     if(r+c)%2:nb[r*4+c//2]=P.get(s[r*8+c],0)
  else:sl(1);continue
  b=nb;t=st.get('turn',st.get('side'))
  sd=1 if t in('white','w',1)else(-1 if t in('black','b',-1)else sd)
  if st.get('over',st.get('game_over')):break
  if me is None:
   y=st.get('you',st.get('color'))
   me=1 if y in('white','w',1)else(-1 if y in('black','b',-1)else sd)
  if ex is not None and bytes([x+2 for x in b])==ex:sl(.5);continue
  ex=None
  if sd!=me:sl(.5);continue
  mv=bestmove(b,sd)
  if not mv:http(url,'resign');break
  apply(b,mv);sd=-sd;ex=bytes([x+2 for x in b]);http(url,mvstr(mv))
if __name__=='__main__':
 u=os.getenv('MAKEFUN_ENV_URL')
 if u:run_env(u)
