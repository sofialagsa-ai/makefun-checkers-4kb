import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
ST=[];JP=[]
for i in range(32):
 r,f=i//4,(i%4)*2+i//4%2
 st=[];jp=[]
 for dr in(-1,1):
  for dc in(-1,1):
   r1,f1=r+dr,f+dc
   if 0<=r1<8 and 0<=f1<8:
    st.append((r1*4+f1//2,dr))
    r2,f2=r+2*dr,f+2*dc
    if 0<=r2<8 and 0<=f2<8: jp.append((r1*4+f1//2,r2*4+f2//2,dr))
 ST.append(st);JP.append(jp)
VAL={"b":1,"B":2,"w":-1,"W":-2,".":0}
CTR=(13,14,17,18)
def gen(b,t):
 caps=[];quiet=[]
 for i,p in enumerate(b):
  if not p or (p>0)!=(t>0): continue
  king=abs(p)==2;fwd=1 if t>0 else -1;last=7 if t>0 else 0
  def dfs(bb,pos,path):
   pc=bb[pos]
   for mid,land,dr in JP[pos]:
    if not king and dr!=fwd: continue
    m=bb[mid]
    if m and (m>0)!=(t>0) and not bb[land]:
     nb=bb[:];nb[pos]=0;nb[mid]=0
     cr=abs(pc)==1 and land//4==last
     nb[land]=pc*2 if cr else pc
     if cr: caps.append((path+[land],nb,1))
     else:
      n=len(caps);dfs(nb,land,path+[land])
      if len(caps)==n: caps.append((path+[land],nb,1))
  dfs(b,i,[i])
  for tgt,dr in ST[i]:
   if not king and dr!=fwd: continue
   if not b[tgt]:
    nb=b[:];nb[i]=0
    nb[tgt]=p*2 if abs(p)==1 and tgt//4==last else p
    quiet.append(([i,tgt],nb,0))
 return caps if caps else quiet
def mob(b,t):
 n=0;fwd=1 if t>0 else -1
 for i,p in enumerate(b):
  if p and (p>0)==(t>0):
   king=abs(p)==2
   for tgt,dr in ST[i]:
    if (king or dr==fwd) and not b[tgt]: n+=1
   for mid,land,dr in JP[i]:
    if (king or dr==fwd) and b[mid] and (b[mid]>0)!=(t>0) and not b[land]: n+=4
 return n
def ev(b,t):
 s=3*(mob(b,1)-mob(b,-1))
 for i,p in enumerate(b):
  if not p: continue
  sg=1 if p>0 else -1;r=i//4
  if abs(p)==1:
   v=100+(r if sg>0 else 7-r)*6
   if i in CTR: v+=10
   if r==(0 if sg>0 else 7): v+=8
  else: v=300+(16 if i in CTR else 0)
  s+=sg*v
 return s*t
N=[0]
class X(Exception): pass
def search(b,t,dep,al,be):
 N[0]+=1
 if N[0]>9000: raise X
 ms=gen(b,t)
 if not ms: return -99999-dep,None
 if dep<=0:
  if ms[0][2]: dep=1
  else: return ev(b,t),None
 ms.sort(key=lambda m:(-m[2],-len(m[0])))
 best=-10**9;bm=None
 for path,nb,cap in ms:
  sc=-search(nb,-t,dep-1,-be,-al)[0]
  if sc>best: best,bm=sc,path
  if best>al: al=best
  if al>=be: break
 return best,bm
def name(i): return "abcdefgh"[(i%4)*2+i//4%2]+str(i//4+1)
def choose(pos,legal):
 f=pos.split();t=1 if f[1]=="b" else -1
 b=[VAL[ch] for ch in f[0]]
 bm=None;N[0]=0
 for d in (2,4,6):
  try: bm=search(b,t,d,-10**9,10**9)[1]
  except X: break
 if bm is None: bm=gen(b,t)[0][0]
 mv="".join(name(x) for x in bm)
 def rank(m):
  p=[m[i:i+2] for i in range(0,len(m),2)]
  jumps=len(p)-1 if abs(int(p[1][1])-int(p[0][1]))==2 else 0
  return (-jumps,p[-1][1] not in "18")
 if mv in legal:
  return [mv]+sorted((m for m in legal if m!=mv),key=rank)
 return sorted(legal,key=rank)
def post(path,body):
 req=urllib.request.Request(U+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(req) as r: return json.load(r)
 except urllib.error.HTTPError as e:
  if path=="/move" and e.code==400: return None
  sys.exit(f"{path}: HTTP {e.code}")
while True:
 g=post("/game",{})
 if g["status"]=="done": break
 while g["status"]=="your_move":
  legal=g["legal_moves"]
  cands=[legal[0]] if len(legal)==1 else choose(g["position"],legal)
  for cand in cands:
   r=post("/move",{"game":g["game"],"move":cand})
   if r is not None: g=r;break
  else: sys.exit("all legal moves refused")
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
