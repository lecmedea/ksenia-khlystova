"""Export only the reference fragments actually needed by the live sculpture.
Full user source views remain local and are never packed in the public blend/GLB.
"""
import bpy,numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent

def reference_fragment(kind):
 name='Derived reference '+kind
 if name in bpy.data.images:return bpy.data.images[name]
 source=bpy.data.images.load(str(ROOT/'reference/woman-views/view-09.png'),check_existing=True)
 width,height=source.size;pixels=np.empty(width*height*4,dtype=np.float32);source.pixels.foreach_get(pixels)
 left,top,right,bottom=(340,45,490,240)if kind=='face'else(531,690,631,790)
 region=np.ascontiguousarray(pixels.reshape(height,width,4)[height-bottom:height-top,left:right])
 image=bpy.data.images.new(name,width=right-left,height=bottom-top,alpha=True)
 image.colorspace_settings.name='sRGB';image.pixels.foreach_set(region.ravel());image.file_format='PNG';image.pack()
 if source.users==0:bpy.data.images.remove(source)
 return image
