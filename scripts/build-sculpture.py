"""Local approximate visual-hull mesh. No upload or external generation.
Front surface retains the generated image. Back/depth are estimated, not scanned anatomy.
"""
from PIL import Image,ImageFilter,ImageDraw
import numpy as np,struct,json,io
from pathlib import Path
im=Image.open('public/assets/sculpture.png').convert('RGBA')
w=240;h=round(w*im.height/im.width);im=im.resize((w,h),Image.Resampling.LANCZOS)
mask=im.getchannel('A').point(lambda v:255 if v>35 else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
# Fill enclosed transparent holes; these are optical reflections, not holes in anatomy.
flood=mask.copy();ImageDraw.floodfill(flood,(0,0),128,thresh=0)
a=np.array(mask)>0;a|=np.array(flood)==0
# Keep the largest connected component, excluding isolated fireflies and butterfly flecks.
from collections import deque
seen=np.zeros_like(a);components=[]
for yy,xx in zip(*np.where(a)):
 if seen[yy,xx]:continue
 q=deque([(yy,xx)]);seen[yy,xx]=1;component=[]
 while q:
  cy,cx0=q.popleft();component.append((cy,cx0))
  for dy,dx in [(1,0),(-1,0),(0,1),(0,-1)]:
   ny,nx=cy+dy,cx0+dx
   if 0<=ny<h and 0<=nx<w and a[ny,nx] and not seen[ny,nx]:seen[ny,nx]=1;q.append((ny,nx))
 components.append(component)
a[:]=False
for yy,xx in max(components,key=len):a[yy,xx]=True
# Ignore disconnected tiny specks around the sculpture.
ys,xs=np.where(a);cx=(xs.min()+xs.max())/2; scale=8/(ys.max()-ys.min()); ymax=ys.max()
verts=[];uv=[];indices=[];ids={}
for y in range(h):
 runs=[];start=None
 for x in range(w+1):
  inside=x<w and a[y,x]
  if inside and start is None:start=x
  if not inside and start is not None:
   if x-start>2:runs.append((start,x-1))
   start=None
 for left,right in runs:
  mid=(left+right)/2;rx=max((right-left)/2,1)
  yy=(ymax-y)*scale
  # Depth follows the local limb width; glass head/torso are gently rounded.
  rz=min(rx*scale*.34,.22 if yy>6.8 else .28)
  for x in range(left,right+1):
   z=rz*max(0,1-((x-mid)/rx)**2)**.5
   for side in [0,1]:
    ids[(x,y,side)]=len(verts);verts.append(((x-cx)*scale,yy,z if side==0 else -z));uv.append((x/(w-1),y/(h-1)))
front=[];back=[]
for y in range(h-1):
 for x in range(w-1):
  for side,out in [(0,front),(1,back)]:
   q=[ids.get((x,y,side)),ids.get((x+1,y,side)),ids.get((x,y+1,side)),ids.get((x+1,y+1,side))]
   for tri in [(0,2,1),(1,2,3)]:
    if all(q[k] is not None for k in tri):
     v=[q[k] for k in tri];out.extend(v if side==0 else v[::-1])
# Stitch the silhouette boundary closed.
for (x,y,s),v in list(ids.items()):
 if s:continue
 for dx,dy in [(1,0),(0,1)]:
  end=ids.get((x+dx,y+dy,0))
  if end is None:continue
  if dx: boundary=not ((x,y-1,0) in ids and (x,y+1,0) in ids)
  else: boundary=not ((x-1,y,0) in ids and (x+1,y,0) in ids)
  if boundary:back.extend([v,end,ids[(x,y,1)],end,ids[(x+dx,y+dy,1)],ids[(x,y,1)]])
depth=np.zeros((h,w),dtype=np.float32)
for (x,y,side),idx in ids.items():
 if side==0:depth[y,x]=verts[idx][2]
depth=np.array(Image.fromarray(depth).filter(ImageFilter.GaussianBlur(1.5))) if False else depth
# Normalized 5-row smoothing preserves the silhouette while softening estimated depth.
for repeat in range(3):
 weights=np.array([1,2,3,2,1],dtype=np.float32)
 smoothed=np.zeros_like(depth);den=np.zeros_like(depth)
 for offset,weight in zip(range(-2,3),weights):
  shifted=np.roll(depth,offset,axis=0);valid=np.roll(a,offset,axis=0)
  smoothed+=shifted*weight*valid;den+=weight*valid
 depth=smoothed/np.maximum(den,1)
for (x,y,side),idx in ids.items():
 v=verts[idx];verts[idx]=(v[0],v[1],float(depth[y,x])*(1 if side==0 else -1))
verts=np.array(verts,dtype='<f4'); uv=np.array(uv,dtype='<f4');norm=np.zeros_like(verts)
for tri in np.array(front+back).reshape(-1,3):
 n=np.cross(verts[tri[1]]-verts[tri[0]],verts[tri[2]]-verts[tri[0]])
 for k in tri:norm[k]+=n
norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-8)
blob=bytearray();views=[];acc=[]
def view(data,target=None):
 while len(blob)%4:blob.append(0)
 o=len(blob);blob.extend(data);v={'buffer':0,'byteOffset':o,'byteLength':len(data)}
 if target:v['target']=target
 views.append(v);return len(views)-1
def accessor(array,typ,component,target,minmax=False):
 v=view(array.tobytes(),target);d={'bufferView':v,'componentType':component,'count':len(array),'type':typ}
 if minmax:d.update(min=array.min(axis=0).tolist(),max=array.max(axis=0).tolist())
 acc.append(d);return len(acc)-1
p=accessor(verts,'VEC3',5126,34962,True);n=accessor(norm,'VEC3',5126,34962);u=accessor(uv,'VEC2',5126,34962)
f=accessor(np.array(front,dtype='<u4'),'SCALAR',5125,34963);b=accessor(np.array(back,dtype='<u4'),'SCALAR',5125,34963)
png=io.BytesIO();Image.open('public/assets/sculpture.png').resize((768,round(768*h/w))).save(png,format='PNG');iv=view(png.getvalue())
gltf={'asset':{'version':'2.0','generator':'Local image-based visual hull; estimated depth and back'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],'meshes':[{'primitives':[{'attributes':{'POSITION':p,'NORMAL':n,'TEXCOORD_0':u},'indices':f,'material':0},{'attributes':{'POSITION':p,'NORMAL':n,'TEXCOORD_0':u},'indices':b,'material':1}]}],'materials':[{'name':'Botanical front','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':.05,'roughnessFactor':.2},'doubleSided':True},{'name':'Crystal back','pbrMetallicRoughness':{'baseColorFactor':[.8,1,1,.5],'metallicFactor':.05,'roughnessFactor':.08},'alphaMode':'BLEND','doubleSided':True}],'textures':[{'source':0}],'images':[{'bufferView':iv,'mimeType':'image/png'}],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
j=json.dumps(gltf,separators=(',',':')).encode();j+=b' '*((-len(j))%4);blob+=b'\0'*((-len(blob))%4)
out=struct.pack('<III',0x46546c67,2,12+8+len(j)+8+len(blob))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(blob),0x004e4942)+blob
Path('public/assets/woman.glb').write_bytes(out)
print(len(verts),'vertices;',len(front+back)//3,'triangles;',len(out),'bytes')
