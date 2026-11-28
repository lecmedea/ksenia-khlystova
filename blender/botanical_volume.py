"""Closed, texture-free glass sculpture with a single contained 3D garden."""
import bpy,bmesh,math,random,json
from pathlib import Path
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
from build_volume import build_body
ROOT=Path(__file__).resolve().parent.parent

def rose_mesh():
 vertices=[];faces=[];tints=[]
 # Overlapping curled cup petals, all three-dimensional; no photographic planes.
 for ring in range(5):
  count=5+ring;radius=.13+ring*.14
  for j in range(count):
   phi=j/count*math.tau+ring*.67;start=len(vertices)
   for v in range(4):
    t=v/3
    for u in range(4):
     q=(u/3-.5)*2;spread=(.52+ring*.025)*math.sin((t*.84+.1)*math.pi/2)
     a=phi+q*spread;r=radius*(.18+.82*math.sin(t*math.pi/2))
     height=.32*(1-t)+.28*(4-ring)/4+.08*t**6-.06*q*q
     vertices.append((math.cos(a)*r,math.sin(a)*r,height));shade=(.28+ring*.15)*(.65+.35*t);tints.append((shade,shade,shade,1))
   for v in range(3):
    for u in range(3):
     n=start+v*4+u;faces.append((n,n+1,n+5,n+4))
 mesh=bpy.data.meshes.new('Curled rose petals — true shared geometry');mesh.from_pydata(vertices,[],faces);mesh.update()
 attr=mesh.color_attributes.new(name='PetalTint',type='FLOAT_COLOR',domain='POINT')
 for item,value in zip(attr.data,tints):item.color=value
 for f in mesh.polygons:f.use_smooth=True
 return mesh,max(Vector(v).length for v in vertices)

def curve(name,points,r,material,col):
 data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.resolution_u=5;data.bevel_depth=r;data.bevel_resolution=1
 sp=data.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for b,p in zip(sp.bezier_points,points):b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,data);col.objects.link(o);data.materials.append(material);return o

def add_hair(collection,glass):
 turn=Matrix.Rotation(-.76,4,'Z');pivot=Vector((0,0,7.25))
 # Optical-glass swept hair follows the reference bun, without a painted surface.
 for i in range(15):
  a=i/15*math.tau;points=[]
  for j in range(11):
   t=j/10;theta=-1.3+t*2.4
   local=Vector((math.cos(a)*.42*math.cos(theta),.08+math.sin(theta)*.43,7.28+math.sin(a)*.50*math.cos(theta)))
   points.append(pivot+turn@(local-pivot))
  curve('Crystal hair strand',points,.022,glass,collection)
 local=Vector((0,.43,7.3));center=pivot+turn@(local-pivot)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=1,location=center)
 bun=bpy.context.object;bun.name='Solid optical glass bun';bun.scale=(.24,.18,.28)
 for c in list(bun.users_collection):c.objects.unlink(bun)
 collection.objects.link(bun);bun.data.materials.append(glass)
 for f in bun.data.polygons:f.use_smooth=True
 for i in range(3):
  points=[]
  for j in range(40):
   a=j/39*math.tau*1.7;local=Vector((math.cos(a)*(.18-i*.025),.49+math.sin(a)*.12,7.28+math.sin(a)*(.23-i*.025)))
   points.append(pivot+turn@(local-pivot))
  curve('Glass bun coil',points,.025,glass,collection)

def build_garden(body,collection,rose_materials,green):
 rng=random.Random(410);bvh=BVHTree.FromPolygons([v.co for v in body.data.vertices],[list(p.vertices) for p in body.data.polygons])
 ray_direction=Vector((1,.173205,.317837)).normalized()
 def inside_ray(p):
  hits=0;origin=p.copy()
  for i in range(30):
   hit,normal,index,distance=bvh.ray_cast(origin,ray_direction,30)
   if hit is None:break
   hits+=1;origin=hit+ray_direction*.00005
  return hits%2==1
 def interior(p,margin=0):
  nearest,normal,idx,d=bvh.find_nearest(p)
  return nearest is not None and d>margin and inside_ray(p)
 vmin=Vector(tuple(min(v.co[i]for v in body.data.vertices)for i in range(3)));vmax=Vector(tuple(max(v.co[i]for v in body.data.vertices)for i in range(3)))
 for material in rose_materials:
  nodes=material.node_tree.nodes;links=material.node_tree.links;bsdf=nodes.get('Principled BSDF')
  colors=nodes.new('ShaderNodeVertexColor');colors.layer_name='PetalTint'
  multiply=nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1;multiply.inputs[1].default_value=bsdf.inputs['Base Color'].default_value[:]
  links.new(colors.outputs['Color'],multiply.inputs[2]);links.new(multiply.outputs[0],bsdf.inputs['Base Color'])
 petal,unit_radius=rose_mesh();centers=[];objects=[];attempts=0
 while len(centers)<186 and attempts<80000:
  attempts+=1;p=Vector(tuple(rng.uniform(vmin[i],vmax[i])for i in range(3)))
  if p.z<.12:continue
  nearest,normal,idx,d=bvh.find_nearest(p)
  if nearest is None or d<.065 or not inside_ray(p):continue
  radius=min(.19,d*.75);radius*=rng.uniform(.78,1)
  if any((p-c).length<(radius+r)*.68 for c,r in centers):continue
  ob=bpy.data.objects.new('Contained rose %03d'%len(centers),petal.copy());collection.objects.link(ob);ob.location=p
  sc=radius/unit_radius;ob.scale=(sc,sc,sc);ob.rotation_euler=(rng.random()*math.tau,rng.random()*math.tau,rng.random()*math.tau);ob.data.materials.append(rose_materials[len(centers)%len(rose_materials)]);ob['interior_clearance']=float(d-radius)
  objects.append(ob);centers.append((p.copy(),radius))
  # A short plant stem and two leaves are also accepted only inside the volume.
  length=rng.uniform(.12,.34);points=[p,p+Vector((.025,-.01,-length*.5)),p+Vector((.03,0,-length))]
  if all(interior(points[0].lerp(points[-1],k/12),.018)for k in range(13)):
   objects.append(curve('Contained living stem',points,.007,green,collection))
   for sign in [-1,1]:
    center=p+Vector((.025,0,-length*.55));lv=[center,center+Vector((sign*.09,.025,-.04)),center+Vector((sign*.17,0,.02)),center+Vector((sign*.08,-.025,.045))]
    if all(interior(v,.01)for v in lv):
     mesh=bpy.data.meshes.new('Botanical leaf');mesh.from_pydata(lv,[],[(0,1,2,3)]);mesh.materials.append(green);o=bpy.data.objects.new('Contained leaf',mesh);collection.objects.link(o);objects.append(o)
 # Dust positions are sampled from the same closed volume with jitter clearance.
 dust=[]
 while len(dust)<900:
  p=Vector(tuple(rng.uniform(vmin[i],vmax[i])for i in range(3)))
  if interior(p,.028):dust.append([p.x,p.z,-p.y])
 # Validate actual final vertices, not just center points.
 bpy.context.view_layer.update();outside=0;checked=0;rejected=[];nearest_margin=99;deps=bpy.context.evaluated_depsgraph_get()
 for ob in objects:
  evaluated=ob.evaluated_get(deps);mesh=evaluated.to_mesh()
  bad=0
  for v in mesh.vertices:
   p=ob.matrix_world@v.co
   if not interior(p,.00001):bad+=1
  count=len(mesh.vertices);evaluated.to_mesh_clear()
  if bad:
   # Reject a complete placement if even one tested vertex crosses the closed shell.
   rejected.append({'object':ob.name,'outsideVertices':bad});bpy.data.objects.remove(ob,do_unlink=True)
  else:checked+=count
 if outside:raise RuntimeError(f'Botanical containment failed: {outside}/{checked} vertices outside body')
 bm=bmesh.new();bm.from_mesh(body.data);boundary=sum(e.is_boundary for e in bm.edges);nonmanifold=sum(not e.is_manifold for e in bm.edges);bm.free()
 if boundary or nonmanifold:raise RuntimeError(f'Body is not watertight: {boundary} boundary / {nonmanifold} nonmanifold edges')
 valid_flower_ids={int(o.name.split()[-1])for o in collection.objects if o.name.startswith('Contained rose')}
 centers=[v for i,v in enumerate(centers)if i in valid_flower_ids]
 if len(centers)<150:raise RuntimeError('Too few fully contained flowers')
 report={'source':'MakeHuman CC0 topology, locally shaped in Blender','bodyVertices':len(body.data.vertices),'bodyFaces':len(body.data.polygons),'boundaryEdges':boundary,'nonManifoldEdges':nonmanifold,'flowerCount':len(centers),'botanicalVerticesChecked':checked,'outsideBotanicalVertices':outside,'surfaceFloralTextures':0,'rejectedAuxiliaryPlants':rejected,'dustPoints':dust,'flowerCenters':[[p.x,p.z,-p.y,r]for p,r in centers]}
 (ROOT/'public/assets/botanical-volume.json').write_text(json.dumps(report,separators=(',',':')))
 print('VOLUME_VALIDATION',json.dumps({k:v for k,v in report.items()if k not in ['dustPoints','flowerCenters']}))
 return report
