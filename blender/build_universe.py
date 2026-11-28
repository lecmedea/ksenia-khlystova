"""Run with Blender 4/5: blender --background --python blender/build_universe.py.
Builds an editable local scene, exports the sculpture and environment for WebGL.
The sculpture uses an image-derived visual hull; depth/back anatomy are approximate.
"""
import bpy,math,random,json,os
from mathutils import Vector
from pathlib import Path
random.seed(24)
ROOT=Path(__file__).resolve().parent.parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES';scene.cycles.samples=32
scene.render.resolution_x=1440;scene.render.resolution_y=1000;scene.render.resolution_percentage=65
scene.world.color=(.018,.035,.045)
def mat(name,color,metal=0,rough=.4,emission=0,transmission=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;p.inputs['Transmission Weight'].default_value=transmission;p.inputs['IOR'].default_value=1.46
 if emission:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
 return m
crystal=mat('Optical crystal — transmission',(.65,.94,.93),.04,.075,0,1)
bark=mat('Emerald bark',(.025,.083,.062),.1,.85)
leafmat=mat('Bioluminescent fern',(.045,.28,.19),.15,.5,.3)
rootmat=mat('Luminous underground roots',(.12,.52,.39),.15,.4,1.2)
rose=[mat('Rose '+str(i),c,.03,.38,.15) for i,c in enumerate([(.64,.09,.24),(.84,.27,.43),(.91,.5,.65),(.6,.25,.52)])]
def collection(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
sculpture=collection('01 — Glass woman (editable visual hull)');botany=collection('02 — Living botanical interior');forest=collection('03 — Forest and roots');magic=collection('04 — Fireflies and butterflies');cameras=collection('05 — Scroll spiral camera')
def move(obj,col):
 for c in list(obj.users_collection):c.objects.unlink(obj)
 col.objects.link(obj);return obj
# Import the full-height silhouette mesh with its true photographic front texture.
bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/assets/woman.glb'))
woman=[]
for o in list(bpy.context.selected_objects):
 if o.type=='MESH':
  move(o,sculpture);o.name='Glass woman — image-based full-height shell';woman.append(o)
  for p in o.data.polygons:p.use_smooth=True
  for m in o.data.materials:
   if m is None:continue
   p=m.node_tree.nodes.get('Principled BSDF')
   if p:
    p.inputs['Roughness'].default_value=.12;p.inputs['Coat Weight'].default_value=1
    p.inputs['Transmission Weight'].default_value=.25 if 'front' in m.name.lower() else .95
    p.inputs['IOR'].default_value=1.46
# Tube curves remain editable in .blend and are converted only for web export.
def tube(name,pts,r,material,col):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=6;cu.bevel_depth=r;cu.bevel_resolution=2
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for idx,(b,p) in enumerate(zip(sp.bezier_points,pts)):
  b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO';b.radius=(1-idx/max(len(pts)-1,1))*.88+.12 if 'tree' in name.lower() or 'branch' in name.lower() else 1
 ob=bpy.data.objects.new(name,cu);col.objects.link(ob);ob.data.materials.append(material);return ob
# Blender Z is vertical; Three.js Y is vertical after glTF conversion.
petal_verts=[];petal_faces=[]
for k in range(3):
 count=5+k*3
 for j in range(count):
  a=j/count*math.tau+k*.52;start=len(petal_verts)
  for v in range(5):
   t=v/4
   for u in range(5):
    q=(u/4-.5)*1.6;rad=.13+k*.12+t*.30
    petal_verts.append((math.cos(a+q)*rad,math.sin(a+q)*rad,.1*k+.17*math.sin(t*math.pi)-.1*q*q))
  for v in range(4):
   for u in range(4):
    n=start+v*5+u;petal_faces.append((n,n+1,n+6,n+5))
petal_mesh=bpy.data.meshes.new('Rose petals — linked optimized mesh');petal_mesh.from_pydata(petal_verts,[],petal_faces);petal_mesh.update()
for i in range(74):
 z=.35+random.random()*5.4;width=.26 if z>6.7 else .12 if z>6.15 else .5 if z>5 else .4 if z>3.5 else .2
 x=(random.random()-.5)*width*2
 if z<3.5:x+=.29 if i%2 else -.29
 y=(random.random()-.5)*.04
 o=bpy.data.objects.new('Interior rose %02d'%i,petal_mesh.copy());botany.objects.link(o);o.location=(x,y,z);s=.04+random.random()*.05;o.scale=(s,s,s);o.rotation_euler=(random.random()*2,random.random()*2,random.random()*6);o.data.materials.append(rose[i%4])
 for p in o.data.polygons:p.use_smooth=True
 tube('Living stem %02d'%i,[(x,y,z),(x*.8,y-.02,z-.25),(x*.65,y,z-.55)],.008,leafmat,botany)
for i in range(25):
 a=i*2.399;r=7+random.random()*13;x=math.cos(a)*r;y=math.sin(a)*r;h=10+random.random()*13
 pts=[(x+math.sin(j*.7+i)*j*.35,y+math.cos(j*.6+i)*j*.3,j*h/5) for j in range(6)]
 tube('Ancient tree %02d'%i,pts,.22+random.random()*.3,bark,forest)
 for j in range(3):
  start=pts[2+j];tip=(start[0]+math.sin(i+j)*4,start[1]+math.cos(i+j)*4,start[2]+3)
  tube('Crown branch', [start,((start[0]+tip[0])/2,(start[1]+tip[1])/2,start[2]+2),tip],.06,bark,forest)
  end=(math.cos(a+j)*2,math.sin(a+j)*2,-3.5)
  tube('Underground root',[(x,y,0),(x*.65,y*.65,-1),(end[0]*1.3,end[1]*1.3,-2.5),end],.065+random.random()*.08,rootmat if j==0 else bark,forest)
# Fern fronds, linked leaves, luminous seeds.
bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,radius=1);template=bpy.context.object;leafmesh=template.data.copy();bpy.data.objects.remove(template,do_unlink=True)
for i in range(140):
 a=random.random()*math.tau;r=3+random.random()*15
 o=bpy.data.objects.new('Fern leaf',leafmesh);forest.objects.link(o);o.location=(math.cos(a)*r,math.sin(a)*r,random.random()*.5);o.scale=(.06,.025,.35+random.random()*.4);o.rotation_euler=(random.random()*.7,random.random()*.6,a);o.data.materials.clear();o.data.materials.append(leafmat)
underworld=collection('06 — Underground luminous root network')
for i in range(24):
 a=i*2.399;r=2.2+random.random()*1.5
 pts=[(.18*math.cos(a),.18*math.sin(a),0),(math.cos(a)*1.1,math.sin(a)*1.1,-.65),(math.cos(a+.2)*r,math.sin(a+.2)*r,-1.7),(math.cos(a+.7)*r*.55,math.sin(a+.7)*r*.55,-3.4)]
 tube('Luminous closeup root %02d'%i,pts,.025+random.random()*.045,rootmat,underworld)
fireflymat=mat('Firefly gold',(.9,.72,.34),0,.3,6)
for i in range(100):
 o=bpy.data.objects.new('Firefly',leafmesh);magic.objects.link(o);o.location=((random.random()-.5)*18,(random.random()-.5)*18,random.random()*11-2);o.scale=(.012,.012,.012);o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(fireflymat)
# Continuous two-turn descent and underground ending. The website uses the same control points.
campts=[];webpts=[]
for i in range(141):
 p=i/140;a=p*math.pi*4;r=3.65+math.sin(p*math.pi)*1.4+(max(0,p-.87)*24);z=7.35-p*8.7
 campts.append((math.sin(a)*r,-math.cos(a)*r,z+.12));webpts.append([math.sin(a)*r,z+.12,math.cos(a)*r])
path=tube('Scroll camera spiral — two turns, face to roots',campts,0,rootmat,cameras);path.data.path_duration=840
bpy.ops.object.camera_add(location=campts[0]);camera=move(bpy.context.object,cameras);camera.name='Scroll camera';camera.data.lens=43;scene.camera=camera
for i,p in enumerate(campts):
 camera.location=p;target=Vector((0,0,7.35-i/140*8.7));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler();camera.keyframe_insert(data_path='location',frame=1+i*6);camera.keyframe_insert(data_path='rotation_euler',frame=1+i*6)
scene.frame_start=1;scene.frame_end=841
for a in bpy.data.actions:
 try:
  for fc in a.fcurves:
   for key in fc.keyframe_points:key.interpolation='LINEAR'
 except AttributeError:pass
for name,loc,energy,color,size in [('Moon softbox',(-4,-5,10),1800,(.62,1,1),5),('Rose rim',(4,3,7),1500,(1,.4,.65),4),('Face reflection',(-1,-3,8),700,(1,.85,.7),2)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.color=color;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,5))-o.location).to_track_quat('-Z','Y').to_euler()
# Reference backdrop is packed into .blend. The web scene maps it to a distant sphere.
ref=bpy.data.images.load(str(ROOT/'public/assets/forest.webp'));ref.pack()
scene.world.use_nodes=True
wn=scene.world.node_tree.nodes;links=scene.world.node_tree.links
environment=wn.new('ShaderNodeTexEnvironment');environment.image=ref
links.new(environment.outputs['Color'],wn.get('Background').inputs['Color']);wn.get('Background').inputs['Strength'].default_value=.28

scene['reference_image']='User reference + generated full-body continuation; local estimated depth'
scene['scroll_camera']='Two-turn spiral. Scroll up reverses. End below feet among roots.'
scene['limitations']='Back and depth are locally estimated visual hull, not photogrammetry or a detailed sculpt. Refine in Blender for exact all-angle likeness.'
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/inner-universe.blend'))
# Export sculpture after Blender shading pass; botany is kept as separate 3D meshes.
bpy.ops.object.select_all(action='DESELECT')
for c in [sculpture,botany]:
 for o in c.objects:o.select_set(True)
bpy.context.view_layer.objects.active=woman[0]
bpy.ops.object.duplicate();bpy.ops.object.convert(target='MESH');bpy.ops.object.join()
exported_sculpture=list(bpy.context.selected_objects)

bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/woman-blender.glb'),use_selection=True,export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
for o in exported_sculpture:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in forest.objects:o.select_set(True)
bpy.context.view_layer.objects.active=next(iter(forest.objects))
bpy.ops.object.duplicate();bpy.ops.object.convert(target='MESH');bpy.ops.object.join()
exported_forest=list(bpy.context.selected_objects)

bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/forest-blender.glb'),use_selection=True,export_format='GLB',export_animations=False)
for o in exported_forest:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in underworld.objects:o.select_set(True)
bpy.context.view_layer.objects.active=next(iter(underworld.objects))
bpy.ops.object.duplicate();bpy.ops.object.convert(target='MESH');bpy.ops.object.join()
exported_roots=list(bpy.context.selected_objects)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/roots-blender.glb'),use_selection=True,export_format='GLB',export_animations=False)
for o in exported_roots:bpy.data.objects.remove(o,do_unlink=True)
(ROOT/'public/assets/camera-path.json').write_text(json.dumps(webpts))
# Save a clear art-direction overview camera in addition to the animated close-up camera.
bpy.ops.object.camera_add(location=(10,-16,8));overview=bpy.context.object;overview.name='Full-body review camera';overview.rotation_euler=(Vector((0,0,4))-overview.location).to_track_quat('-Z','Y').to_euler();overview.data.lens=55
scene.camera=overview;scene.render.filepath=str(ROOT/'blender/preview.png');scene.render.resolution_percentage=50
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/inner-universe.blend'))
if os.environ.get('KSENIA_RENDER')=='1':bpy.ops.render.render(write_still=True)
print('BLENDER_SCENE_READY')
