"""Silhouette fitting from the owner's orthographic-like front/back/profile references."""
import json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent.parent

def fit_body(positions,arm_ids,used):
 data=json.loads((ROOT/'reference/woman-views/profiles.json').read_text())
 def profile(name,z):
  table=data[name]['bounds'];idx=min(159,max(0,int(z/.05)));t=(z-table[idx][0])/.05
  return tuple(table[idx][k]*(1-t)+table[idx+1][k]*t for k in [1,2])
 # Measure the torso/leg bins before fitting; arm vertices never determine torso width.
 bins={}
 for j,p in enumerate(positions):
  if used[j] in arm_ids:continue
  key=int(p.z/.1);bins.setdefault(key,[]).append(p.copy())
 bounds={};inner_bounds={}
 for key,pts in bins.items():
  bounds[key]=(max(abs(p.x)for p in pts),min(p.y for p in pts),max(p.y for p in pts))
  inner_bounds[key]=min(abs(p.x)for p in pts)
 for j,p in enumerate(positions):
  if p.z>6.55:continue
  key=int(p.z/.1)
  if key not in bounds:continue
  lower=int(p.z/.1-.5);fraction=p.z/.1-.5-lower
  a=bounds.get(lower,bounds[key]);b=bounds.get(lower+1,bounds[key])
  half,front,back=tuple(a[k]*(1-fraction)+b[k]*fraction for k in range(3))
  target_left,target_right=profile('back',p.z);target_half=max(.08,(target_right-target_left)/2)
  side_front,side_back=profile('side',p.z)
  if used[j] not in arm_ids:
   if half>.02:p.x*=max(.8,min(1.13,target_half/half))
   if back-front>.03:
    t=(p.y-front)/(back-front);new_y=side_front+(side_back-side_front)*t
    p.y=p.y*.32+new_y*.68
   if p.z<3.3:
    close=min(1,max(0,(3.3-p.z)/.65));inner=inner_bounds.get(lower,inner_bounds[key])*(1-fraction)+inner_bounds.get(lower+1,inner_bounds[key])*fraction
    shift=min(.16,max(0,inner*.8-.025));p.x-=(1 if p.x>0 else -1)*shift*close
  else:
   # Bring the relaxed hands/forearms alongside the same hip silhouette.
   if p.z<5.8:
    factor=min(1,max(0,(5.8-p.z)/1.5));side=1 if p.x>=0 else -1
    p.x=side*(abs(p.x)-.32*factor)
    p.y=p.y*(1-.75*factor)+.04*.75*factor
 return positions
