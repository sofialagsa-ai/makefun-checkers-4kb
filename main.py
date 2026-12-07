import os,sys,json
from urllib.request import Request,urlopen
# 8x8 English draughts. Board list[64], row0=Black home (top).
# 1/2 = White man/king, -1/-2 = Black man/king. White moves to row0.
ALL=[(-1,-1),(-1,1),(1,-1),(1,1)]
def gen(b,t):
 ms=[];own=t
 for i,p in enumerate(b):
  if not p or (p>0)!=(own>0): continue
  r,c=divmod(i,8);caps=[]
  def dfs(bb,pos,path):
   r,c=divmod(pos,8);piece=bb[pos];any_=False
   for dr,dc in ALL:
    r2,c2=r+2*dr,c+2*dc
    if 0<=r2<8 and 0<=c2<8:
     mid=(r+dr)*8+(c+dc);land=r2*8+c2
     if bb[mid] and (bb[mid]>0)!=(own>0) and not bb[land]:
      nb=bb[:];nb[pos]=0;nb[mid]=0
      pr=abs(piece)==1 and ((own>0 and r2==0) or (own<0 and r2==7))
      nb[land]=piece*2 if pr else piece;any_=True
      if pr: caps.append((path+[land],nb,1))
      else:
       n=len(caps);dfs(nb,land,path+[land])
       if len(caps)==n: caps.append((path+[land],nb,1))
   return any_
  dfs(b,i,[i])
  if caps: ms+=caps;continue
  fwd=-1 if own>0 else 1
  dirs=ALL if abs(p)==2 else [(fwd,-1),(fwd,1)]
  for dr,dc in dirs:
   r1,c1=r+dr,c+dc
   if 0<=r1<8 and 0<=c1<8 and not b[r1*8+c1]:
    nb=b[:];nb[i]=0
    pr=abs(p)==1 and ((own>0 and r1==0) or (own<0 and r1==7))
    nb[r1*8+c1]=p*2 if pr else p
    ms.append(([i,r1*8+c1],nb,0))
 caps=[m for m in ms if m[2]]
 return caps if caps else ms
def mob(b,t):
 n=0;fwd=-1 if t>0 else 1
 for i,p in enumerate(b):
  if p and (p>0)==(t>0):
   r,c=divmod(i,8)
   for dr,dc in ALL:
    r1,c1=r+dr,c+dc
    if 0<=r1<8 and 0<=c1<8:
     q=b[r1*8+c1]
     if not q:
      if abs(p)==2 or dr==fwd: n+=1
     elif (q>0)!=(t>0):
      r2,c2=r+2*dr,c+2*dc
      if 0<=r2<8 and 0<=c2<8 and not b[r2*8+c2]: n+=4
 return n
CTR={19,20,27,28,35,36,43,44}
def ev(b,t):
 s=0
 for i,p in enumerate(b):
  if not p: continue
  r,c=divmod(i,8);sg=1 if p>0 else -1
  if abs(p)==1:
   adv=(7-r) if sg>0 else r;v=100+adv*7
   if i in CTR: v+=9
   if (sg>0 and r==7) or (sg<0 and r==0): v+=7
   if (sg>0 and r==6) or (sg<0 and r==1): v+=4
  else:
   v=315+(14 if i in CTR else 0)
  s+=sg*v
 s+=3*(mob(b,1)-mob(b,-1))
 return s*t
def search(b,t,dep,al,be):
 ms=gen(b,t)
 if not ms: return -100000-dep,None
 if dep==0:
  if ms[0][2]: dep=1
  else: return ev(b,t),None
 best=-10**9;bm=None
 for path,nb,cap in ms:
  sc=-search(nb,-t,dep-1,-be,-al)[0]
  if sc>best: best,bm=sc,path
  al=max(al,best)
  if al>=be: break
 return best,bm
def best_move(b,t,dep=6):
 return search(b,t,dep,-10**9,10**9)[1]
def start_board():
 b=[0]*64
 for r in range(3):
  for c in range(8):
   if (r+c)%2: b[r*8+c]=-1
 for r in range(5,8):
  for c in range(8):
   if (r+c)%2: b[r*8+c]=1
 return b
def name(i):
 r,c=divmod(i,8);return chr(97+c)+str(8-r)
def notation(path): return "".join(name(x) for x in path)
def play_env():
 # Adapter for MAKEFUN_ENV_URL (exact JSON schema is in the kit only;
 # this assumes GET -> {"board":[64 ints],"turn":1|-1}, POST {"move":"c3d4"}).
 url=os.environ["MAKEFUN_ENV_URL"]
 while True:
  try: st=json.loads(urlopen(Request(url,headers={"Accept":"application/json"}),timeout=10).read())
  except Exception: break
  if not isinstance(st,dict) or "board" not in st: break
  bb=st["board"]
  if isinstance(bb,str): bb=[int(x) for x in bb.split(",")]
  mv=best_move(list(bb),st.get("turn",1))
  if mv is None: break
  try: urlopen(Request(url,data=json.dumps({"move":notation(mv)}).encode(),headers={"Content-Type":"application/json"},method="POST"),timeout=10).read()
  except Exception: break
if __name__=="__main__":
 if os.environ.get("MAKEFUN_ENV_URL"): play_env()
 else: print(notation(best_move(start_board(),1)))
