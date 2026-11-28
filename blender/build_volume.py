"""True volumetric sculpture from CC0 MakeHuman topology; no image projection.
Run in local Blender with auto-execution disabled. Assets and sources remain editable.
"""
import bpy,bmesh,math,random,json,sys
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reference_fit import fit_body
random.seed(410)
def build_body(collection):
 verts=[];faces=[];group=''
 for line in (ROOT/'reference/makehuman/base.obj').read_text().splitlines():
  fields=line.split()
  if not fields:continue
  if fields[0]=='v':verts.append(Vector(tuple(map(float,fields[1:4]))))
  elif fields[0]=='g':group=fields[1]
  elif fields[0]=='f' and group=='body':faces.append([int(k.split('/')[0])-1 for k in fields[1:]])
 for filename in ['caucasian-female-young.target','universal-female-young-averagemuscle-averageweight.target']:
  for line in (ROOT/'reference/makehuman'/filename).read_text().splitlines():
   t=line.split()
   if len(t)==4 and t[0].isdigit():verts[int(t[0])]+=Vector(tuple(map(float,t[1:])))
 used=sorted({v for f in faces for v in f});remap={old:i for i,old in enumerate(used)}
 lo=min(verts[i].y for i in used);hi=max(verts[i].y for i in used);scale=8/(hi-lo)
 # Follow arm connectivity so the relaxed pose never catches lateral thigh vertices.
 adjacency={i:set() for i in used}
 for f in faces:
  for a,b in zip(f,f[1:]+f[:1]):adjacency[a].add(b);adjacency[b].add(a)
 arms=set()
 for side in [-1,1]:
  eligible={i for i in used if side*verts[i].x*scale>.79}
  seed=max(eligible,key=lambda i:side*verts[i].x);queue=[seed];component={seed}
  while queue:
   i=queue.pop()
   for j in adjacency[i]:
    if j in eligible and j not in component:component.add(j);queue.append(j)
  arms.update(component)
 positions=[]
 for i in used:
  v=verts[i];p=Vector((v.x*scale,-v.z*scale,(v.y-lo)*scale))
  # Relax the A-pose into a quiet standing pose. Torso and hands stay continuous.
  side=1 if p.x>0 else -1
  if i in arms:
   weight=min(1,max(0,(abs(p.x)-.79)/.22));angle=side*math.radians(24)*weight
   pivot=Vector((side*.78,0,6.13));p=pivot+Matrix.Rotation(angle,4,'Y')@(p-pivot)
  # The reference's head turns gently left; blend through the neck.
  if p.z>6.48:
   blend=min(1,max(0,(p.z-6.48)/.4));pivot=Vector((0,0,6.48));p=pivot+Matrix.Rotation(-.64*blend,4,'Z')@(p-pivot)
  p=Matrix.Rotation(-.12,4,'Z')@p
  positions.append(p)
 positions=fit_body(positions,arms,used)
 mesh=bpy.data.meshes.new('Volumetric female anatomy — CC0 base');mesh.from_pydata(positions,[],[[remap[i] for i in f]for f in faces]);mesh.update()
 ob=bpy.data.objects.new('Crystal woman — continuous 360-degree body',mesh);collection.objects.link(ob)
 bm=bmesh.new();bm.from_mesh(mesh);boundaries=[e for e in bm.edges if e.is_boundary]
 if boundaries:bmesh.ops.holes_fill(bm,edges=boundaries,sides=0)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
 for p in mesh.polygons:p.use_smooth=True
 # Subdivision preserves true facial, hand and foot topology rather than an extruded photo.
 bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 sub=ob.modifiers.new('Sculpture surface refinement','SUBSURF');sub.levels=1;sub.render_levels=1;bpy.ops.object.modifier_apply(modifier=sub.name)
 ob.select_set(False)
 return ob
if __name__=='__main__':
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 c=bpy.data.collections.new('Crystal sculpture');bpy.context.scene.collection.children.link(c);body=build_body(c)
 m=bpy.data.materials.new('Clay review');m.diffuse_color=(.4,.65,.61,1);body.data.materials.append(m)
 scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
 scene.render.resolution_x=560;scene.render.resolution_y=900;scene.render.resolution_percentage=100
 scene.world.color=(.02,.03,.04)
 for label,a in [('front',0),('side',math.pi/2),('back',math.pi)]:
  bpy.ops.object.camera_add(location=(math.sin(a)*14,-math.cos(a)*14,4.4));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,4.2))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=9.1;scene.camera=cam;scene.render.filepath=str(ROOT/f'tmp/revision/body-{label}.png');bpy.ops.render.render(write_still=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/body-volume-review.blend'))
 print('BODY_VOLUME',len(body.data.vertices),len(body.data.polygons))
