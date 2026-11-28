from PIL import Image
import numpy as np,json
from pathlib import Path
root=Path(__file__).resolve().parent.parent
profiles={}
for name,index in [('front',9),('side',8),('back',2)]:
 a=np.array(Image.open(root/f'reference/woman-views/view-{index:02d}.png'));mask=a[:,:,3]>170
 rows=np.where(mask.sum(1)>15)[0];top,bottom=int(rows[0]),int(rows[-1]);s=8/(bottom-top);cx=470
 result=[]
 for z in np.linspace(0,8,161):
  yy=int(round(bottom-z/s));xx=np.where(mask[max(0,min(yy,mask.shape[0]-1))])[0]
  runs=[r for r in np.split(xx,np.where(np.diff(xx)>1)[0]+1)if len(r)>5]
  if not runs:result.append([float(z),0,0]);continue
  if z<3.5:
   left=min(r[0]for r in runs);right=max(r[-1]for r in runs)
  elif z<5.7:
   core=min(runs,key=lambda r:abs((r[0]+r[-1])/2-cx));left,right=core[0],core[-1]
  else:
   core=max(runs,key=len);left,right=core[0],core[-1]
  result.append([float(z),float((left-cx)*s),float((right-cx)*s)])
 profiles[name]={'image':f'view-{index:02d}.png','top':top,'bottom':bottom,'pixelsPerUnit':1/s,'centerX':cx,'bounds':result}
(root/'reference/woman-views/profiles.json').write_text(json.dumps(profiles,indent=2))
print('Silhouette profiles recorded')
