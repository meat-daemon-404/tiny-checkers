# tiny-checkers: 4KB English draughts engine for make.fun.
# Move rules + eval shape after checkers-lite (MIT, ljiang9); search is
# iterative-deepening alpha-beta, fixed node budget, transposition table,
# history ordering, capture extension. Deterministic: no clock, no random.
import json,os,sys,urllib.request as r
U=os.environ.get("MAKEFUN_ENV_URL")or sys.exit("no env")
F="abcdefgh"
A=[];V=[[],[],[],[],[]]
W=[-130,-100,0,100,130]
Y=((0,1,2,3),(0,1),(),(2,3),(0,1,2,3))
for i in range(32):
 q=i//4;f=(i%4)*2+(q&1);x=[]
 for a,b in((-1,-1),(-1,1),(1,-1),(1,1)):
  c=q+a;e=f+b;g=q+2*a;h=f+2*b
  x.append((c*4+(e-(c&1))//2 if 0<=c<8 and 0<=e<8 and (c+e)%2==0 else -1,g*4+(h-(g&1))//2 if 0<=g<8 and 0<=h<8 and (g+h)%2==0 else -1))
 A.append(x)
 a=[0,0,2,4,7,11,16,0]
 m=a[q]+(3 if 2<=q<=5 and 2<=f<=5 else 0)-(f in(0,7))+(8 if q==0 and f in(2,6) else 4 if q==0 and f==4 else 0)
 w=a[7-q]+(3 if 2<=q<=5 and 2<=f<=5 else 0)-(f in(0,7))+(8 if q==7 and f in(1,5) else 4 if q==7 and f==3 else 0)
 k=3*(min(f,7-f)+min(q,7-q))-6
 V[0].append(-130-k);V[1].append(-100-w);V[3].append(100+m);V[4].append(130+k)
N=0;L=8000;T={};H=[0]*2048
class S(Exception):pass
def C(b,i,p,s,P,c,o):
 y=0;z=7 if s==1 else 0
 for d in Y[p+2]:
  m,l=A[i][d]
  if l<0 or b[l] or not b[m] or b[m]*s>0 or m in c:continue
  y=1;q=b[m];b[m]=0;b[i]=0;b[l]=p
  if abs(p)==1 and l//4==z:o.append((P+(l,),c+(m,),(-len(c)-1,-1,0)))
  else:C(b,l,p,s,P+(l,),c+(m,),o)
  b[m]=q;b[i]=p;b[l]=0
 if not y and len(P)>1:o.append((P,c,(-len(c),0,0)))
def G(b,s):
 c=[];o=[]
 for i in range(32):
  p=b[i]
  if p and p*s>0:o.append(i);C(b,i,p,s,(i,),(),c)
 if c:return c
 q=[];z=7 if s==1 else 0;h=0 if s==1 else 1024
 for i in o:
  p=b[i];v=abs(p)==1
  for d in Y[p+2]:
   m,_=A[i][d]
   if m>=0 and not b[m]:q.append(((i,m),(),(0,-1 if v and m//4==z else 0,-H[h+i*32+m])))
 return q
def M(b,v):
 P,t=v[0],v[1];p=b[P[0]];w=p;b[P[0]]=0;T=[]
 for x in t:T.append(b[x]);b[x]=0
 if abs(p)==1 and P[-1]//4==(7 if p>0 else 0):p*=2
 b[P[-1]]=p
 return w,T
def K(b,v,u):
 P,t=v[0],v[1];w,T=u;b[P[-1]]=0
 for x,y in zip(t,T):b[x]=y
 b[P[0]]=w
def E(b):
 m=s=n=0
 for i,x in enumerate(b):
  if x:s+=V[x+2][i];m+=W[x+2];n+=1
 return s+m*(24-n)//96
def R(b,s,d,a,e,y):
 global N;N+=1
 if N>L:raise S
 v=G(b,s)
 if not v:return -100000+y
 if d==0 and not v[0][1]:return E(b)*s
 k=(tuple(b),s,d);t=T.get(k)
 if t:
  z,f,o=t
  if f==0 or(f==1 and z>=e)or(f==2 and z<=a):return z
 else:o=None
 if o:
  v.sort(key=lambda m:m[2])
  for j,m in enumerate(v):
   if m[0]==o[0] and m[1]==o[1]:v.insert(0,v.pop(j));break
 else:v.sort(key=lambda m:m[2])
 B=-10**9;z=v[0];A0=a
 for m in v:
  u=M(b,m)
  try:w=-R(b,-s,d-1 if d else 0,-e,-A0,y+1)
  finally:K(b,m,u)
  if w>B:B=w;z=m
  if B>A0:A0=B
  if A0>=e:
   if not m[1] and m[0][-1]//4!=(7 if s==1 else 0):H[(0 if s==1 else 1024)+m[0][0]*32+m[0][-1]]+=d*d+1
   break
 T[k]=(B,2 if B<=a else 1 if B>=e else 0,z)
 return B
def D(b,s):
 global N
 v=G(b,s)
 if len(v)<2:return v[0] if v else None
 v.sort(key=lambda m:m[2]);B=v[0]
 for d in range(1,31):
  N=0
  try:
   o=[]
   for m in v:
    u=M(b,m)
    try:w=-R(b,-s,d-1,-10**9,10**9,1)
    finally:K(b,m,u)
    o.append((w,m))
   o.sort(key=lambda t:-t[0]);B=o[0][1];v=[m for _,m in o]
   if o[0][0]>=100000-128:break
  except S:break
 return B
def P(p,y):
 q=r.Request(U+p,data=json.dumps(y).encode(),headers={"content-type":"application/json"})
 try:
  with r.urlopen(q)as z:return json.load(z)
 except Exception as x:sys.exit(f"{p}: {x}")
while 1:
 g=P("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  t=g["position"].split();b=[{".":0,"b":1,"B":2,"w":-1,"W":-2}[c] for c in t[0]];s=1 if t[1]=="b" else -1
  m=D(b,s)
  if m is None:u=g["legal_moves"][0]
  else:
   u=""
   for i in m[0]:
    q=i//4;u+=F[(i%4)*2+(q&1)]+str(q+1)
   if u not in g["legal_moves"]:u=g["legal_moves"][0]
  g=P("/move",{"game":g["game"],"move":u})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
