import json,os,urllib.request
U=os.environ["MAKEFUN_ENV_URL"]
F="abcdefgh"
DR=(1,1,-1,-1);DF=(-1,1,-1,1)
S=[-1]*128;J=[-1]*128
for q in range(32):
 r=q>>2;f=(q&3)*2|(q>>2&1)
 for d in range(4):
  a=r+DR[d];c=f+DF[d]
  if 0<=a<8 and 0<=c<8:S[q*4+d]=a*4+(c>>1)
  a+=DR[d];c+=DF[d]
  if 0<=a<8 and 0<=c<8:J[q*4+d]=a*4+(c>>1)
def CL(p):return 0 if p<3 else 1
def MN(p):return p==1 or p==3
def CR(c,q):return q>27 if c==0 else q<4
def SQ(q):return F[(q&3)*2|(q>>2&1)]+str((q>>2)+1)
def P(n):return (ord(n[1])-49)*4+(ord(n[0])-97>>1)
def M(a,b):return ((a>>2)+(b>>2))//2*4+((((a&3)*2|(a>>2&1))+((b&3)*2|(b>>2&1)))//2>>1)
def jmp(b,c,fr,q,p,cp,pt,o,d0,d1):
 a=0
 for d in range(d0,d1+1):
  g=J[q*4+d]
  if g<0 or b[g]:continue
  m=S[q*4+d]
  if not b[m] or CL(b[m])==c:continue
  a=1;v=b[m];b[m]=0
  if MN(p)and CR(c,g):o.append((fr,g,cp+(m,),pt+(g,)))
  else:jmp(b,c,fr,g,p,cp+(m,),pt+(g,),o,d0,d1)
  b[m]=v
 if not a and cp:o.append((fr,q,cp,pt))
def gen(b,c):
 o=[];k=0
 for q in range(32):
  p=b[q]
  if not p or CL(p)!=c:continue
  d0,d1=(0,3) if p==2 or p==4 else ((0,1) if c==0 else (2,3))
  for d in range(d0,d1+1):
   g=J[q*4+d]
   if g<0 or b[g]:continue
   m=b[S[q*4+d]]
   if m and CL(m)!=c:k=1;break
  if k:break
 if k:
  for q in range(32):
   p=b[q]
   if not p or CL(p)!=c:continue
   d0,d1=(0,3) if p==2 or p==4 else ((0,1) if c==0 else (2,3))
   b[q]=0;jmp(b,c,q,q,p,(),(q,),o,d0,d1);b[q]=p
 else:
  for q in range(32):
   p=b[q]
   if not p or CL(p)!=c:continue
   d0,d1=(0,3) if p==2 or p==4 else ((0,1) if c==0 else (2,3))
   for d in range(d0,d1+1):
    g=S[q*4+d]
    if g>=0 and not b[g]:o.append((q,g,(),(q,g)))
 return o
def ev(b):
 s=0
 for q in range(32):
  p=b[q]
  if not p:continue
  r=q>>2;f=(q&3)*2|(q>>2&1)
  if p==1:v=100+r*4
  elif p==3:v=100+(7-r)*4
  else:v=140+3-abs(r-3)+3-abs(f-3)
  s+=v if p<3 else -v
 if s>0:s+=8
 elif s<0:s-=8
 return s
N=0;BUD=7000
def neg(b,c,d,a,z):
 global N
 N+=1
 ms=gen(b,c)
 if not ms:return -30000-d
 if d<1 and not ms[0][2]:return ev(b) if c==0 else -ev(b)
 ms.sort(key=lambda m:-len(m[2]))
 bt=-30001
 for f,t,cp,_ in ms:
  p=b[f];n=p+1 if (MN(p)and CR(c,t)) else p
  sv=[b[x] for x in cp];b[f]=0
  for x in cp:b[x]=0
  b[t]=n
  v=-neg(b,1-c,d-1,-z,-a)
  b[t]=0;b[f]=p
  for x,y in zip(cp,sv):b[x]=y
  if v>bt:
   bt=v
   if v>a:
    a=v
    if a>=z:break
 return bt
def best(b,c,lms):
 global N
 cs=[]
 for s in lms:
  ps=[P(s[i:i+2]) for i in range(0,len(s),2)]
  cs.append((ps[0],ps[-1],tuple(M(ps[i],ps[i+1]) for i in range(len(ps)-1) if abs((ps[i]>>2)-(ps[i+1]>>2))==2)))
 o=sorted(range(len(cs)),key=lambda i:-len(cs[i][2]))
 bi=o[0]
 for d in range(1,14):
  N=0;bb=None;a=-30001
  for i in o:
   f,t,cp=cs[i]
   p=b[f];n=p+1 if (MN(p)and CR(c,t)) else p
   sv=[b[x] for x in cp];b[f]=0
   for x in cp:b[x]=0
   b[t]=n
   v=-neg(b,1-c,d-1,-30001,-a)
   b[t]=0;b[f]=p
   for x,y in zip(cp,sv):b[x]=y
   if bb is None or v>a:a=v;bb=i
   if N>BUD:break
  if N>BUD:break
  bi=bb
 return lms[bi]
def post(p,d):
 q=urllib.request.Request(U+p,json.dumps(d).encode(),{"content-type":"application/json"})
 return json.load(urllib.request.urlopen(q))
while 1:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  s=g["position"].split()
  b=[{'.':0,'b':1,'B':2,'w':3,'W':4}[x] for x in s[0]]
  m=best(b,0 if s[1]=="b" else 1,g["legal_moves"])
  try:g=post("/move",{"game":g["game"],"move":m})
  except Exception:g=post("/move",{"game":g["game"],"move":g["legal_moves"][0]})
