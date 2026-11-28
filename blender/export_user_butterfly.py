"""Prepare the user's textured rigged butterfly in local Blender.
The ZIP references a missing PNG, so use the complete BLEND + provided JPEG.
The BLEND has pose-library actions; add a flight cycle on its actual wing bones.
"""
import bpy,math,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'reference/butterfly-source/butterfly.blend'),load_ui=False,use_scripts=False)
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
def reveal(layer):
 layer.exclude=False;layer.hide_viewport=False;layer.collection.hide_viewport=False
 for child in layer.children:reveal(child)
reveal(bpy.context.view_layer.layer_collection);bpy.context.view_layer.update()
for im in bpy.data.images:
 if im.source=='FILE':
  path=ROOT/'reference/butterfly-source/Texture'/Path(im.filepath.replace('\\','/')).name
  if path.exists():im.filepath=str(path);im.reload();im.pack()
arm=next(o for o in bpy.context.view_layer.objects if o.type=='ARMATURE')
meshes=[o for o in bpy.context.view_layer.objects if o.type=='MESH' and any(m.type=='ARMATURE' and m.object==arm for m in o.modifiers)]
for o in [arm]+meshes:o.hide_select=False;o.hide_viewport=False;o.hide_set(False)
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:o.select_set(True)
bpy.context.view_layer.objects.active=next((o for o in meshes if 'torso' in o.name.lower()),meshes[0]);bpy.ops.object.join();model=bpy.context.object;model.name='User butterfly — textured rigged mesh'
arm.animation_data_clear()
for bone in arm.pose.bones:bone.matrix_basis.identity()
scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=25;scene.render.fps=24
wing_bones=[arm.pose.bones[n]for n in ['wing.001','wing.003']if n in arm.pose.bones]
for frame in range(1,26,3):
 phase=(frame-1)/24*math.tau
 for i,bone in enumerate(wing_bones):
  bone.rotation_mode='XYZ';bone.rotation_euler[0]=math.sin(phase)*.70*(1 if i==0 else -1);bone.keyframe_insert(data_path='rotation_euler',frame=frame)
if arm.animation_data and arm.animation_data.action:arm.animation_data.action.name='Butterfly flight'
scene.frame_set(4)
# Keep only the real rig and the merged insect, not hidden modelling helpers/reference planes.
for o in list(scene.objects):
 if o not in [arm,model]:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);model.select_set(True);bpy.context.view_layer.objects.active=model
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/butterfly-user.glb'),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIVE_ACTIONS',export_frame_range=True,export_cameras=False,export_lights=False)
report={'source':'User butterflyBLEND.rar + Texture/Alas mariposa.jpg','geometry':'Original user rig and mesh, merged by material for browser performance','flightBones':[b.name for b in wing_bones],'animation':'Butterfly flight, authored on the supplied rig','note':'The alternate ZIP references an absent red-wing PNG; complete BLEND/JPEG used instead.'}
(ROOT/'blender/butterfly-source-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/butterfly-packed.blend'))
print('USER_BUTTERFLY_READY',json.dumps(report))
