"""Static UV facial appearance from the owner's reference, on actual 3D geometry.
Only the skin/eyes/lips patch is mapped. The closed body and internal garden remain 3D.
"""
import bpy,math
from pathlib import Path
from mathutils import Vector
from reference_textures import reference_fragment
ROOT=Path(__file__).resolve().parent.parent
POLYGON=[(370,60),(418,65),(461,102),(476,143),(483,189),(452,216),(418,232),(389,225),(373,205),(362,182),(351,160),(362,138),(358,105)]
def polygon_mask(x,y):
 inside=False;distance=1e9
 for i,(ax,ay)in enumerate(POLYGON):
  bx,by=POLYGON[(i+1)%len(POLYGON)]
  if(ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:inside=not inside
  dx,dy=bx-ax,by-ay;t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/max(dx*dx+dy*dy,1)))
  distance=min(distance,math.hypot(x-(ax+t*dx),y-(ay+t*dy)))
 return min(1,distance/16)if inside else 0

def add_reference_face(body,collection):
 source=reference_fragment('face')
 vertices=[];faces=[];uvs=[];alphas=[];mapping={}
 for face in body.data.polygons:
  if -.69*face.normal.x-.72*face.normal.y<-.05 or -.69*face.center.x-.72*face.center.y<.18 or not 6.8<face.center.z<7.95:continue
  weights=[]
  for idx in face.vertices:
   p=body.data.vertices[idx].co;x=490+p.x*203.375;y=1642-p.z*203.375;n=body.data.vertices[idx].normal;fade=max(0,min(1,(-.69*n.x-.72*n.y+.05)/.65));depth=max(0,min(1,(-.69*p.x-.72*p.y-.18)/.12));weights.append(polygon_mask(x,y)*fade*depth)
  if max(weights)<.01:continue
  newface=[]
  for idx,alpha in zip(face.vertices,weights):
   if idx not in mapping:
    v=body.data.vertices[idx];p=v.co+v.normal*.003;mapping[idx]=len(vertices);vertices.append(p);uvs.append(((490+p.x*203.375-340)/150,1-(1642-p.z*203.375-45)/195));alphas.append(alpha)
   newface.append(mapping[idx])
  faces.append(newface)
 mesh=bpy.data.meshes.new('Reference-matched face, fixed UV on 3D anatomy');mesh.from_pydata(vertices,[],faces);mesh.update()
 uv=mesh.uv_layers.new(name='UVMap')
 for poly in mesh.polygons:
  poly.use_smooth=True
  for li in poly.loop_indices:uv.data[li].uv=uvs[mesh.loops[li].vertex_index]
 colors=mesh.color_attributes.new(name='PetalTint',type='FLOAT_COLOR',domain='POINT')
 for item,alpha in zip(colors.data,alphas):item.color=(1,1,1,alpha)
 material=bpy.data.materials.new('Reference face — skin eyes lips only');material.use_nodes=True
 if hasattr(material,'surface_render_method'):material.surface_render_method='BLENDED'
 nodes=material.node_tree.nodes;links=material.node_tree.links;bsdf=nodes.get('Principled BSDF');tex=nodes.new('ShaderNodeTexImage');tex.image=source
 links.new(tex.outputs['Color'],bsdf.inputs['Base Color']);bsdf.inputs['Roughness'].default_value=.36
 attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='PetalTint';links.new(attr.outputs['Alpha'],bsdf.inputs['Alpha'])
 mesh.materials.append(material);ob=bpy.data.objects.new('Reference facial features on true 3D head',mesh);collection.objects.link(ob)
 print('REFERENCE_FACE_PATCH',len(vertices),len(faces))
 return ob
