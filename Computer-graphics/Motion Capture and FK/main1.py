import numpy as np
import matplotlib.pyplot as plt
import math

# ==========================================
# ส่วนที่ 1: Data Parsing & Structure (โหลดไฟล์)
# ==========================================
def load_asf(file_path):
    skeleton = {}
    with open(file_path, 'r') as f: lines = f.readlines()
    
    in_bonedata = False; current_bone = None
    for line in lines:
        line = line.strip()
        if line == ':bonedata': in_bonedata = True; continue
        if line == ':hierarchy': in_bonedata = False; continue
        if in_bonedata:
            if line.startswith('name '): 
                current_bone = line.split()[1]
                skeleton[current_bone] = {'dir': np.zeros(3), 'len': 0.0, 'axis': np.zeros(3), 'axis_order': 'XYZ', 'dof': [], 'children': []}
            elif line.startswith('direction '): skeleton[current_bone]['dir'] = np.array([float(x) for x in line.split()[1:4]])
            elif line.startswith('length '): skeleton[current_bone]['len'] = float(line.split()[1])
            elif line.startswith('axis '):
                parts = line.split()
                skeleton[current_bone]['axis'] = np.array([float(x) for x in parts[1:4]])
                if len(parts) > 4: skeleton[current_bone]['axis_order'] = parts[4]
            elif line.startswith('dof '):
                skeleton[current_bone]['dof'] = line.split()[1:]
    
    in_hierarchy = False
    for line in lines:
        line = line.strip()
        if line == ':hierarchy': in_hierarchy = True; continue
        if in_hierarchy:
            if line == 'begin': continue
            if line == 'end': break
            parts = line.split()
            if len(parts) >= 2:
                parent = parts[0]; children = parts[1:]
                if parent == 'root':
                    skeleton['root'] = {'dir': np.zeros(3), 'len': 0.0, 'axis': np.zeros(3), 'axis_order': 'XYZ', 'dof': ['tx','ty','tz','rx','ry','rz'], 'children': children}
                elif parent in skeleton: skeleton[parent]['children'] = children
    return skeleton

def load_amc(file_path, skeleton):
    frames = []
    current_frame = {}
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or line.startswith(':'): continue
            tokens = line.split()
            bone_name = tokens[0]
            if len(tokens) == 1 and bone_name.isdigit():
                if current_frame: frames.append(current_frame)
                current_frame = {}
            elif bone_name in skeleton:
                current_frame[bone_name] = [float(x) for x in tokens[1:]]
    if current_frame: frames.append(current_frame)
    return frames

# ==========================================
# ส่วนที่ 2: Forward Kinematics 
# ==========================================
def euler_matrix(angles, order='XYZ'):
    rx, ry, rz = np.radians(angles)
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    
    R = np.eye(3)
    for axis in order:
        if axis == 'X': R = R @ Rx
        elif axis == 'Y': R = R @ Ry
        elif axis == 'Z': R = R @ Rz
    return R

def compute_fk(bone_name, parent_pos, parent_G, amc_data, skeleton, positions):
    b = skeleton[bone_name]
    
    if bone_name == 'root':
        amc = amc_data.get('root', [0]*6)
        base_pos = np.array(amc[0:3])
        G = euler_matrix(amc[3:6], 'XYZ')
        tip_pos = base_pos
    else:
        C = euler_matrix(b['axis'], b['axis_order'])
        try:
            C_inv = np.linalg.inv(C)
        except:
            C_inv = np.eye(3)
        
        amc_angles = [0.0, 0.0, 0.0]
        if bone_name in amc_data:
            amc = amc_data[bone_name]
            dof = b['dof']
            for i, axis in enumerate(dof):
                if axis == 'rx': amc_angles[0] = amc[i]
                elif axis == 'ry': amc_angles[1] = amc[i]
                elif axis == 'rz': amc_angles[2] = amc[i]
        
        M = euler_matrix(amc_angles, 'XYZ')
        L = C @ M @ C_inv
        G = parent_G @ L
        
        v = b['dir'] * b['len']
        v_rotated = G @ v
        
        base_pos = parent_pos
        tip_pos = base_pos + v_rotated
        
    positions[bone_name] = {'base': base_pos, 'tip': tip_pos}
    
    for child in b.get('children', []):
        compute_fk(child, tip_pos, G, amc_data, skeleton, positions)

# ==========================================
# ส่วนที่ 3: Visualization & Analysis (พล็อตผลลัพธ์)
# ==========================================
def plot_3d_stick_figure(positions_dict, frame_num=1):
    fig = plt.figure(figsize=(8, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    x_vals, y_vals, z_vals = [], [], []
    leg_bones = ['root', 'rhipjoint', 'rfemur', 'rtibia', 'rfoot']
    
    for bone in leg_bones:
        if bone in positions_dict:
            # ดึงตำแหน่ง 'โคนกระดูก' มาวาด
            pos = positions_dict[bone]['base']
            x_vals.append(pos[0])
            y_vals.append(pos[1])
            z_vals.append(pos[2])
            
    # เติมจุดสุดท้ายคือ 'ปลายเท้า' เพื่อให้เห็นเต็มขา
    if 'rfoot' in positions_dict:
        pos = positions_dict['rfoot']['tip']
        x_vals.append(pos[0])
        y_vals.append(pos[1])
        z_vals.append(pos[2])
        
    # สลับแกน Z กับ Y ตอนวาด (ตามมาตรฐานกราฟ 3D)
    ax.plot(x_vals, z_vals, y_vals, marker='o', color='b', linestyle='-', linewidth=2, markersize=8)
    
    # --- แก้ไขกราฟบิดเบี้ยว: ล็อกสัดส่วน 1:1:1 ของทุกแกน ---
    max_range = np.array([max(x_vals)-min(x_vals), max(z_vals)-min(z_vals), max(y_vals)-min(y_vals)]).max()
    mid_x = (max(x_vals)+min(x_vals)) * 0.5
    mid_z = (max(z_vals)+min(z_vals)) * 0.5
    mid_y = (max(y_vals)+min(y_vals)) * 0.5

    ax.set_xlim(mid_x - max_range*0.5, mid_x + max_range*0.5)
    ax.set_ylim(mid_z - max_range*0.5, mid_z + max_range*0.5)
    ax.set_zlim(mid_y - max_range*0.5, mid_y + max_range*0.5)
    # ----------------------------------------------------
    
    ax.set_xlabel('X Axis')
    ax.set_ylabel('Z Axis')
    ax.set_zlabel('Y Axis (Height)')
    ax.set_title(f'Right Leg Stick Figure (Frame {frame_num})')
    ax.view_init(elev=10, azim=45) # ปรับมุมกล้องให้ดูง่าย
    plt.show()

def plot_foot_height_analysis(frames_data, skeleton_data, num_frames=100):
    foot_heights = []
    limit = min(num_frames, len(frames_data))
    
    for i in range(limit):
        current_positions = {}
        # เริ่มต้นตำแหน่งเป็นจุด Origin (0,0,0) และ Identity Matrix เสมอ
        compute_fk('root', np.zeros(3), np.eye(3), frames_data[i], skeleton_data, current_positions)
        
        # เก็บค่าแกน Y (ความสูง) ของปลายเท้า (tip)
        foot_heights.append(current_positions['rfoot']['tip'][1])
        
    plt.figure(figsize=(10, 5))
    plt.plot(range(limit), foot_heights, marker='.', color='red')
    plt.title('Foot Skating Analysis: Right Foot Y-Height (First 100 Frames)')
    plt.xlabel('Frame Number')
    plt.ylabel('Y Height (Up Axis)')
    plt.grid(True)
    plt.show()

# ==========================================
# ส่วนรันโปรแกรมหลัก (Main Execution)
# ==========================================
if __name__ == "__main__":
    # 1. ระบุชื่อไฟล์ (ตรวจสอบให้แน่ใจว่าไฟล์ชื่อตรงกับในโฟลเดอร์)
    asf_filename = "18.asf"
    amc_filename = "18_02.amc"
    
    # 2. โหลดข้อมูล
    print("Loading data...")
    my_skeleton = load_asf(asf_filename)
    motion_frames = load_amc(amc_filename, my_skeleton)
    print(f"Loaded {len(motion_frames)} frames.")
    
    # 3. คำนวณ Frame แรก
    positions_frame_1 = {}
    compute_fk('root', np.zeros(3), np.eye(3), motion_frames[0], my_skeleton, positions_frame_1)
    
    # 4. เรียก Task 4 วาดกราฟ 3D
    plot_3d_stick_figure(positions_frame_1, frame_num=1)
    
    # 5. เรียก Task 5 พล็อต Foot Skating 100 เฟรม
    plot_foot_height_analysis(motion_frames, my_skeleton, num_frames=100)