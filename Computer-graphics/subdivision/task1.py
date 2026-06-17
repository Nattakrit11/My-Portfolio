import bpy
import bmesh
from collections import Counter
import sys

# --- เปลี่ยนเส้นทางไฟล์ตรงนี้ให้ตรงกับในเครื่องของคุณ ---
obj_path = 'mesh_uv.obj' 
# -----------------------------------------------

print('\n=== Starting Topology Analysis ===')

# 1. ลบวัตถุเริ่มต้นทั้งหมดในฉากก่อน
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# 2. Import face_low.obj (ใช้คำสั่งใหม่สำหรับ Blender 4.0+)
bpy.ops.wm.obj_import(filepath=obj_path)

# ดึง object ที่เพิ่งโหลดเข้ามา
obj = bpy.context.selected_objects[0]
bpy.context.view_layer.objects.active = obj

# 3. สร้าง BMesh เพื่อวิเคราะห์ topology
bm = bmesh.new()
bm.from_mesh(obj.data)
bm.verts.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# 4. หา Valence ของแต่ละจุดยอด
valence_list = [len(v.link_edges) for v in bm.verts]
valence_count = Counter(valence_list)

print('=== Topology Analysis Results ===')
print(f'Total Vertices: {len(bm.verts)}')
print(f'Total Edges: {len(bm.edges)}')
print(f'Total Faces: {len(bm.faces)}')
print(f'Valence distribution: {dict(sorted(valence_count.items()))}')

# 5. ระบุ Extraordinary Vertices (valence != 4)
extraordinary = [v.index for v in bm.verts if len(v.link_edges) != 4]
print(f'Extraordinary Vertices (deg != 4): {len(extraordinary)} points')
print(f'Index list (first 20): {extraordinary[:20]}')

bm.free()
print('=== Analysis Done ===\n')