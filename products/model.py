"""Any product from a 3D file the client supplies (.glb, .gltf, .obj, .stl, .fbx)."""
from kit.studio import *

def build(c):
    """c: file (path), rotate_z (degrees), detail_at / label_at (0..1 of height), color (only for files without materials)"""
    f = os.path.abspath(c['file']); ext = f.rsplit('.', 1)[-1].lower(); before = set(bpy.data.objects)
    if ext in ('glb', 'gltf'): bpy.ops.import_scene.gltf(filepath=f)
    elif ext == 'obj': bpy.ops.wm.obj_import(filepath=f)
    elif ext == 'stl': bpy.ops.wm.stl_import(filepath=f)
    elif ext == 'fbx': bpy.ops.import_scene.fbx(filepath=f)
    else: raise SystemExit(f'Unsupported product file: .{ext}')
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.type in ('LIGHT', 'CAMERA'): new.remove(o); bpy.data.objects.remove(o)
    plain = mat('plain', c.get('color', '#c9c4bb'), .35)
    for o in new:
        if o.type == 'MESH' and not o.data.materials: o.data.materials.append(plain)
    if c.get('rotate_z'):
        R = Matrix.Rotation(math.radians(c['rotate_z']), 4, 'Z')
        for o in new:
            if o.parent is None: o.matrix_world = R @ o.matrix_world
    return dict(lit='all', detail_at=c.get('detail_at', .8), label_at=c.get('label_at', .4))
