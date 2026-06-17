import bpy
from mathutils.bvhtree import BVHTree
import json
import time
import os

# --- ตั้งค่าพาธไฟล์ของคุณตรงนี้ ---
low_obj_path = 'C:/Users/oattn/OneDrive/Desktop/lab_animation/subdivision/mesh_uv.obj'    
high_obj_path = 'C:/Users/oattn/OneDrive/Desktop/lab_animation/subdivision/mesh_uv.obj'  
json_path = 'face_bindings.json' 
# -----------------------------

print('\n=== Starting Task 2: Offset Operator ===')

# 1. เคลียร์ฉาก
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# 2. Import โมเดล (Blender 4.0+)
print('Importing meshes...')
bpy.ops.wm.obj_import(filepath=low_obj_path)
obj_low = bpy.context.selected_objects[0]
obj_low.name = 'face_low'

bpy.ops.wm.obj_import(filepath=high_obj_path)
obj_high = bpy.context.selected_objects[0]
obj_high.name = 'face_high'

# ฟังก์ชันคำนวณ Barycentric
def compute_barycentric(p, va, vb, vc):
    v0 = vb - va
    v1 = vc - va
    v2 = p - va
    dot00 = v0.dot(v0)
    dot01 = v0.dot(v1)
    dot02 = v0.dot(v2)
    dot11 = v1.dot(v1)
    dot12 = v1.dot(v2)
    denom = dot00 * dot11 - dot01 * dot01
    
    if abs(denom) < 1e-10:
        return (1/3, 1/3, 1/3)
    
    inv = 1.0 / denom
    u_val = (dot11 * dot02 - dot01 * dot12) * inv
    v_val = (dot00 * dot12 - dot01 * dot02) * inv
    w_val = 1.0 - u_val - v_val
    return (w_val, u_val, v_val)

# --- PHASE 1: Precompute Binding ---
print('\n[Phase 1] Precomputing Binding...')
t_start = time.perf_counter()

mesh_low = obj_low.data
mesh_high = obj_high.data

bvh = BVHTree.FromObject(obj_low, bpy.context.evaluated_depsgraph_get())

# *** ตัดคำสั่ง calc_normals_split() ออกเพราะ Blender 5.1 ไม่ต้องใช้แล้ว ***

low_verts = [obj_low.matrix_world @ v.co for v in mesh_low.vertices]
low_norms = [v.normal for v in mesh_low.vertices]

bindings = []
for i, vert_high in enumerate(mesh_high.vertices):
    p = obj_high.matrix_world @ vert_high.co
    loc, normal, face_idx, dist = bvh.find_nearest(p)
    
    if face_idx is None:
        bindings.append({'tri': 0, 'u': 1, 'v': 0, 'w': 0, 'd': 0.0})
        continue
        
    face = mesh_low.polygons[face_idx]
    vids = list(face.vertices)[:3]
    
    va, vb, vc = low_verts[vids[0]], low_verts[vids[1]], low_verts[vids[2]]
    u, v, w = compute_barycentric(p, va, vb, vc)
    
    na, nb, nc = low_norms[vids[0]], low_norms[vids[1]], low_norms[vids[2]]
    n_interp = (u*na + v*nb + w*nc).normalized()
    
    P_base = u*va + v*vb + w*vc
    d = (p - P_base).dot(n_interp)
    
    bindings.append({'tri': face_idx, 'u': u, 'v': v, 'w': w, 'd': d})

t_end = time.perf_counter()
print(f'Binding done: {len(bindings)} vertices in {t_end - t_start:.3f}s')

with open(json_path, 'w') as f:
    json.dump(bindings, f)
print(f'Saved bindings to: {json_path}')

# --- PHASE 2: Real-time Evaluation ---
print('\n[Phase 2] Real-time Evaluation (Simulation)...')

with open(json_path, 'r') as f:
    loaded_bindings = json.load(f)

t_start_eval = time.perf_counter()

# *** ตัดคำสั่ง calc_normals_split() ออกใน Phase 2 ด้วย ***

for i, bind in enumerate(loaded_bindings):
    face = mesh_low.polygons[bind['tri']]
    vids = list(face.vertices)[:3]
    
    va, vb, vc = low_verts[vids[0]], low_verts[vids[1]], low_verts[vids[2]]
    na, nb, nc = low_norms[vids[0]], low_norms[vids[1]], low_norms[vids[2]]
    
    u, v, w, d = bind['u'], bind['v'], bind['w'], bind['d']
    
    P_new = u*va + v*vb + w*vc
    N_new = (u*na + v*nb + w*nc).normalized()
    
    final_pos = P_new + (N_new * d)
    
    local_pos = obj_high.matrix_world.inverted() @ final_pos
    mesh_high.vertices[i].co = local_pos

mesh_high.update()
t_end_eval = time.perf_counter()
elapsed_ms = (t_end_eval - t_start_eval) * 1000

print(f'Update time: {elapsed_ms:.2f} ms (Target < 16.67 ms for 60 FPS)')
print('=== Task 2 Done ===\n')