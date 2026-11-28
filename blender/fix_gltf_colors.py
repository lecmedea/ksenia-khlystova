"""Preserve constant albedo multiplied by the active vertex-color layer.
Blender's ACTIVE-color export can omit the constant side of a Multiply node.
Geometry, compression payload, UVs and animation are never altered here.
"""
import json,struct
from pathlib import Path
from palette import ROSE_COLORS

def preserve_rose_factors(path):
 path=Path(path);data=path.read_bytes();n=struct.unpack_from('<I',data,12)[0];document=json.loads(data[20:20+n]);binary_chunks=data[20+n:]
 for material in document.get('materials',[]):
  if material.get('name','').startswith('Rose '):
   index=int(material['name'].split()[-1]);pbr=material.setdefault('pbrMetallicRoughness',{});pbr['baseColorFactor']=[*ROSE_COLORS[index],1]
 encoded=json.dumps(document,separators=(',',':')).encode();encoded+=b' '*((-len(encoded))%4)
 out=struct.pack('<III',0x46546c67,2,12+8+len(encoded)+len(binary_chunks))+struct.pack('<II',len(encoded),0x4e4f534a)+encoded+binary_chunks
 path.write_bytes(out)
if __name__=='__main__':preserve_rose_factors(Path(__file__).resolve().parent.parent/'public/assets/woman-blender.glb')
