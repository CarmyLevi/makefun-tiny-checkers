"""Tiny checkers engine (American rules), stdlib only.
Board: 64-char str, row-major 8x8. '.' empty, r/R red, b/B black
(man/king). Row0 top=black home, row7=red home. Black +1 row, red -1.
Men move fwd, capture any diagonal; kings step 1 any diagonal.
Capture forced; multi-jumps continue; kinging ends turn.
API: initial_board(), legal_moves(b,p)->[((r,c),...)],
apply_move(b,m), best_move(b,p,depth=6), move_str(m)->'5,0-4,1'/'5,0x3,2'
CLI: python3 main.py (demo) | main.py BOARD64 PLAYER [DEPTH] |
stdin lines: board then player [depth]. Prints move_str.
"""
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
def opp(p): return 'b' if p=='r' else 'r'
def initial_board():
 b=['.']*64
 for r in range(8):
  for c in range(8):
   if (r+c)%2==1:
    if r<3:b[r*8+c]='b'
    elif r>4:b[r*8+c]='r'
 return ''.join(b)
def _caps(b,r,c,pc,path):
 # all capture continuations from (r,c); b=list, pc=piece char
 out=[]
 for dr,dc in D:
  mr,mc,lr,lc=r+dr,c+dc,r+2*dr,c+2*dc
  if not(0<=lr<8 and 0<=lc<8):continue
  mid=b[mr*8+mc]
  if mid=='.' or mid.lower()==pc.lower():continue
  if b[lr*8+lc]!='.':continue
  nb=b[:];nb[r*8+c]='.';nb[mr*8+mc]='.'
  np=pc
  if pc=='r' and lr==0:np='R'
  if pc=='b' and lr==7:np='B'
  nb[lr*8+lc]=np
  npth=path+((lr,lc),)
  if np!=pc:out.append(npth)  # kinged: turn ends
  else:
   more=_caps(nb,lr,lc,np,npth)
   out+=more if more else [npth]
 return out
def legal_moves(b,p):
 b=list(b);caps=[];quiet=[]
 fwd=[(-1,-1),(-1,1)] if p=='r' else [(1,-1),(1,1)]
 for r in range(8):
  for c in range(8):
   pc=b[r*8+c]
   if pc=='.' or pc.lower()!=p:continue
   caps+=_caps(b,r,c,pc,((r,c),))
   dirs=D if pc.isupper() else fwd
   for dr,dc in dirs:
    nr,nc=r+dr,c+dc
    if 0<=nr<8 and 0<=nc<8 and b[nr*8+nc]=='.':quiet.append(((r,c),(nr,nc)))
 return caps if caps else quiet
def apply_move(b,m):
 b=list(b);r,c=m[0];pc=b[r*8+c];b[r*8+c]='.'
 for nr,nc in m[1:]:
  if abs(nr-r)==2:b[((r+nr)//2)*8+(c+nc)//2]='.'
  r,c=nr,nc
 if pc=='r' and r==0:pc='R'
 if pc=='b' and r==7:pc='B'
 b[r*8+c]=pc
 return ''.join(b)
def _eval(b,p):
 s=0
 for i,ch in enumerate(b):
  if ch=='.':continue
  r,c=i//8,i%8;v=300 if ch.isupper() else 100
  if not ch.isupper():v+=(7-r if ch=='r' else r)*4
  if 2<=r<=5 and 2<=c<=5:v+=6
  if (ch=='r' and r==7) or (ch=='b' and r==0):v+=4
  s+=v if ch.lower()==p else -v
 return s
def _search(b,p,root,d,a,beta):
 ms=legal_moves(b,p)
 if d==0 or not ms:
  e=_eval(b,root)
  return e-10000 if not ms and p==root else e+10000 if not ms else e
 if p==root:
  best=-10**9
  for m in ms:
   best=max(best,_search(apply_move(b,m),opp(p),root,d-1,a,beta));a=max(a,best)
   if a>=beta:break
  return best
 best=10**9
 for m in ms:
  best=min(best,_search(apply_move(b,m),opp(p),root,d-1,a,beta));beta=min(beta,best)
  if a>=beta:break
 return best
def best_move(b,p,depth=6):
 ms=legal_moves(b,p)
 if not ms:return None
 if len(ms)==1:return ms[0]
 best,bs=ms[0],-10**9
 for m in ms:
  s=_search(apply_move(b,m),opp(p),p,depth-1,-10**9,10**9)
  if s>bs:bs,best=s,m
 return best
def move_str(m):
 if not m:return 'none'
 sep='x' if abs(m[1][0]-m[0][0])==2 else '-'
 return sep.join(f'{r},{c}' for r,c in m)
def _show(b):
 for r in range(8):print(' '.join(b[r*8:r*8+8]))
if __name__=='__main__':
 import sys
 a=sys.argv[1:]
 if a:
  print(move_str(best_move(a[0].strip(),a[1].strip().lower(),int(a[2]) if len(a)>2 else 6)))
 else:
  data=sys.stdin.read().strip() if not sys.stdin.isatty() else ''
  if data:
   t=data.replace('/','\n').split()
   bd=''.join(t[:-1]) if len(t)>1 else t[0]
   pl=t[-1].lower() if len(t)>1 else 'r'
   dep=int(t[-1]) if False else 6
   # allow trailing depth token
   if len(t)>=3 and t[-1].isdigit():dep=int(t[-1]);pl=t[-2].lower();bd=''.join(t[:-2])
   print(move_str(best_move(bd,pl,dep)))
  else:
   bd=initial_board();pl='r'
   print('tiny-checkers demo (depth 4, 6 plies)');_show(bd)
   for i in range(6):
    m=best_move(bd,pl,4)
    if not m:print(pl,'has no moves');break
    print(pl,move_str(m));bd=apply_move(bd,m);pl=opp(pl)
   _show(bd);print('ok')
