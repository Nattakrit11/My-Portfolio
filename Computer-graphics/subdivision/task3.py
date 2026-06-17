import bpy
import time

print('\n=== Starting Task 3: Catmull-Clark Profiling ===')

# 1. เคลียร์ฉาก
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# 2. สร้าง Cube ความละเอียดต่ำสุดๆ (6 Faces) แทนการโหลดไฟล์หนักๆ
bpy.ops.mesh.primitive_cube_add(size=2.0)
obj = bpy.context.active_object
obj.name = 'test_low_poly'

def profile_catmull_clark(obj, max_level=4):
    """
    วัดเวลา Catmull-Clark Subdivision ที่ level k = 1, 2, 3, 4
    """
    results = []
    
    # ดึงค่าเริ่มต้น (Level 0)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh_eval = obj.evaluated_get(depsgraph).to_mesh()
    results.append({
        'k': 0,
        'faces': len(mesh_eval.polygons),
        'vertices': len(mesh_eval.vertices),
        'time_ms': 0.0
    })
    obj.evaluated_get(depsgraph).to_mesh_clear()

    for k in range(1, max_level + 1):
        # รีเซ็ต subdivision modifier
        for mod in obj.modifiers:
            if mod.type == 'SUBSURF':
                obj.modifiers.remove(mod)

        # เพิ่ม Catmull-Clark Subdivision modifier
        mod = obj.modifiers.new(name='Subdivision', type='SUBSURF')
        mod.subdivision_type = 'CATMULL_CLARK'
        mod.levels = k
        mod.render_levels = k

        # Apply และวัดเวลา
        t_start = time.perf_counter()
        depsgraph = bpy.context.evaluated_depsgraph_get()
        obj_eval = obj.evaluated_get(depsgraph)
        mesh_eval = obj_eval.to_mesh()
        t_end = time.perf_counter()

        num_faces = len(mesh_eval.polygons)
        num_vertices = len(mesh_eval.vertices)
        elapsed_ms = (t_end - t_start) * 1000

        results.append({
            'k': k,
            'faces': num_faces,
            'vertices': num_vertices,
            'time_ms': elapsed_ms
        })

        print(f'k={k}: F={num_faces:>8}, V={num_vertices:>8}, t={elapsed_ms:7.2f} ms')
        obj_eval.to_mesh_clear()

    return results

# รันการวิเคราะห์
print('k | Faces    | Vertices | Time (ms)')
print('-'*40)
data = profile_catmull_clark(obj, max_level=4)

# คำนวณอัตราการเติบโต (growth rate)
print('\n=== Growth Rate Analysis ===')
for i in range(1, len(data)):
    face_ratio = data[i]['faces'] / data[i-1]['faces']
    
    # ป้องกันการหารด้วยศูนย์ (สำหรับ Level 0 ที่เวลาเป็น 0)
    if data[i-1]['time_ms'] > 0:
        time_ratio = data[i]['time_ms'] / data[i-1]['time_ms']
        print(f'k={data[i]["k"]}: face_ratio={face_ratio:.2f}x, time_ratio={time_ratio:.2f}x')
    else:
        print(f'k={data[i]["k"]}: face_ratio={face_ratio:.2f}x, time_ratio=N/A (base time is 0)')

print('\nถ้า face_ratio เป็น 4x ทุกรอบ -> ยืนยัน O(4^k) empirically')
print('=== Task 3 Done ===\n')