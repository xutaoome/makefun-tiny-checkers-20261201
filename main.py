import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("e")
D=((-1,-1),(-1,1),(1,-1),(1,1))
J=[];S=[]
for i in range(32):
 r=i//4;f=i%4*2+r%2;j=[];s=[]
 for dr,df in D:
  a=r+dr;b=f+df
  if 0<=a<8 and 0<=b<8:
   q=a*4+(b-a%2)//2;s.append((dr,q))
   c=r+2*dr;d=f+2*df
   if 0<=c<8 and 0<=d<8:j.append((dr,q,c*4+(d-c%2)//2))
 J.append(j);S.append(s)
V=[[0]*32 for _ in range(5)]
for i in range(32):
 r=i//4;c=2 if i%4 in(1,2) else 0
 V[1][i]=100+r*4+c;V[3][i]=-100-(7-r)*4-c
 V[2][i]=300+(c if 1<r<6 else 0);V[4][i]=-300-(c if 1<r<6 else 0)
M={'.':0,'b':1,'B':2,'w':3,'W':4}
def nm(i):return chr(97+i%4*2+(i//4)%2)+str(i//4+1)
def jmps(b,i,p,ph,tk,o,sd):
 for dr,a,l in J[i]:
  if p&1 and dr!=1-2*sd:continue
  q=b[a]
  if q and (q-1)//2!=sd and b[l]==0:
   cr=1 if p&1 and l//4==(7 if sd==0 else 0) else 0
   b[i]=0;b[a]=0;b[l]=p+1 if cr else p
   if cr:o.append((ph+(l,),tk+(a,),1))
   else:
    k=len(o);jmps(b,l,p,ph+(l,),tk+(a,),o,sd)
    if len(o)==k:o.append((ph+(l,),tk+(a,),0))
   b[i]=p;b[a]=q;b[l]=0
def caps(b,sd):
 o=[]
 for i,p in enumerate(b):
  if p and (p-1)//2==sd:jmps(b,i,p,(i,),(),o,sd)
 return o
def gen(b,sd):
 o=caps(b,sd)
 if o:return o
 for i,p in enumerate(b):
  if p and (p-1)//2==sd:
   for dr,a in S[i]:
    if b[a] or p&1 and dr!=1-2*sd:continue
    o.append(((i,a),(),1 if p&1 and a//4==(7 if sd==0 else 0) else 0))
 return o
def ev(b):
 s=0
 for i,p in enumerate(b):
  if p:s+=V[p][i]
 return s
def ap(b,m):
 p=b[m[0][0]];t=[]
 for x in m[1]:t.append(b[x]);b[x]=0
 b[m[0][0]]=0;b[m[0][-1]]=p+1 if m[2] else p
 return p,t
def un(b,m,z):
 p,t=z;b[m[0][-1]]=0;b[m[0][0]]=p
 for x,y in zip(m[1],t):b[x]=y
TT={};N=[0]
class T(Exception):pass
def qs(b,sd,al,be,pl):
 N[0]+=1
 if N[0]>6000:raise T
 ms=gen(b,sd)
 if not ms:return -99999+pl
 if ms[0][1]:al=-10**9
 else:
  st=ev(b) if sd==0 else -ev(b)
  if st>=be:return st
  if st>al:al=st
 for m in ms:
  if m[1]:
   z=ap(b,m);v=-qs(b,1-sd,-be,-al,pl+1);un(b,m,z)
   if v>al:al=v
   if al>=be:break
 return al
def sr(b,sd,d,al,be,pl):
 N[0]+=1
 if N[0]>6000:raise T
 if d<=0:return qs(b,sd,al,be,pl)
 k=(bytes(b),sd);e=TT.get(k)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=al:return e[1]
 ms=gen(b,sd)
 if not ms:return -99999+pl
 oa=al;bv=-10**9;bm=0
 ms.sort(key=lambda m:(-len(m[1]),-m[2]))
 for m in ms:
  z=ap(b,m);v=-sr(b,1-sd,d-1,-be,-al,pl+1);un(b,m,z)
  if v>bv:bv=v;bm=m
  if v>al:al=v
  if al>=be:break
 if len(TT)>100000:TT.clear()
 TT[k]=(d,bv,0 if oa<bv<be else 1 if bv>=be else 2,bm)
 return bv
def ch(b,sd,legal):
 ms=gen(b,sd)
 if not ms:return legal[0]
 if len(ms)==1:s=''.join(nm(x) for x in ms[0][0]);return s if s in legal else legal[0]
 ms.sort(key=lambda m:(-len(m[1]),-m[2]));N[0]=0;bm=ms[0];bs=-10**9
 for d in range(1,13):
  try:
   al=bs
   for m in ms:
    z=ap(b,m);v=-sr(b,1-sd,d-1,-10**9,-al,1);un(b,m,z)
    if v>al:al=v;bm=m
   bs=al
  except T:break
 s=''.join(nm(x) for x in bm[0])
 return s if s in legal else legal[0]
def post(p,y):
 r=urllib.request.Request(U+p,data=json.dumps(y).encode(),headers={'content-type':'application/json'})
 for _ in range(5):
  try:
   with urllib.request.urlopen(r) as x:return json.load(x)
  except Exception:pass
 sys.exit(1)
while 1:
 g=post('/game',{})
 if g.get('status')=='done':break
 while g.get('status')=='your_move':
  q=g['position'].split();b=[M[c] for c in q[0]];sd=0 if q[1]=='b' else 1
  g=post('/move',{'game':g['game'],'move':ch(b,sd,g['legal_moves'])})
 print('game',g.get('game'),g.get('outcome'),g.get('reason'),file=sys.stderr)
