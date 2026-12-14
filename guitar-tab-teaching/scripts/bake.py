import concurrent.futures
from sculpt import sculpt
from pathlib import Path
dest=Path(__file__).parent/'poses'
dest.mkdir(exist_ok=True)
def render(t):
 s,r,p=t
 im=sculpt(s,r,p/6,k=1)
 im.save(dest/f'{s}_{r}_{p}.webp',quality=94,method=5)
if __name__=='__main__':
 jobs=[(s,r,p) for r in (4,5,6) for s in (0,1,2,3,r) for p in range(7) if p or s==r]
 jobs+= [(7,r,0) for r in [4.25,4.5,4.75,5.25,5.5,5.75]]
 with concurrent.futures.ProcessPoolExecutor(3) as ex: list(ex.map(render,jobs))
