import bpy,math,random
from mathutils import Vector,Matrix

def make_bun(body,collection,glass):
 turn=Matrix.Rotation(-.76,4,'Z');pivot=Vector((0,0,7.25));center=pivot+turn@(Vector((0,.45,7.32))-pivot)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=1,location=center)
 ob=bpy.context.object;ob.name='Crystal floral bun shell';ob.rotation_euler[2]=-.76
 for v in ob.data.vertices:
  p=v.co.copy();phi=math.atan2(p.y,p.x);wave=1+.16*math.sin(phi*8+2.5*p.z)*(1-p.z*p.z)+.065*math.cos(p.z*math.pi*5)
  v.co=(p.x*.29*wave,p.y*.27*wave,p.z*.31)
 for c in list(ob.users_collection):c.objects.unlink(ob)
 collection.objects.link(ob);ob.data.materials.append(glass)
 for f in ob.data.polygons:f.use_smooth=True
 ob.select_set(False);bpy.context.view_layer.update();return ob

def add_foliage(col,inside,nearest_distance,bounds,green):
 rng=random.Random(918);minimum,maximum=bounds;objects=[];created=0;attempts=0
 while created<1400 and attempts<90000:
  attempts+=1;p=Vector(tuple(rng.uniform(minimum[i],maximum[i])for i in range(3)))
  if not inside(p,.018):continue
  radius=min(.09,nearest_distance(p)*.6);length=radius*.95;width=radius*.27
  rotation=Matrix.Rotation(rng.random()*math.tau,4,Vector((rng.random(),rng.random(),rng.random())).normalized())
  vertices=[];colors=[]
  for j in range(7):
   t=j/6;axis=(t-.5)*length*2;w=math.sin(math.pi*t)*width
   for side in [-1,0,1]:
    local=Vector((axis,side*w,.12*length*math.sin(math.pi*t)*(1-abs(side))))
    vertices.append(p+rotation@local);shade=.65+.35*rng.random();colors.append((shade,shade*.9,shade*.55,1))
  if not all(inside(v,.004)for v in vertices):continue
  faces=[]
  for j in range(6):
   for side in range(2):
    n=j*3+side;faces.append((n,n+1,n+4,n+3))
  mesh=bpy.data.meshes.new('Small curved leaf');mesh.from_pydata(vertices,[],faces);mesh.materials.append(green)
  attr=mesh.color_attributes.new(name='PetalTint',type='FLOAT_COLOR',domain='POINT')
  for item,color in zip(attr.data,colors):item.color=color
  for f in mesh.polygons:f.use_smooth=True
  ob=bpy.data.objects.new('Contained small foliage',mesh);col.objects.link(ob);objects.append(ob);created+=1
 return objects
