

import numpy as np

from T2 import euler_to_matrix


def compute_fk(bone_name, parent_matrix, motion_data, skeleton_data, global_positions):
    """
    คำนวณ Forward Kinematics แบบ Recursive เพื่อหาตำแหน่ง 3D ของทุกข้อต่อ
    """
    # 1. ดึงข้อมูล Offset ของข้อต่อปัจจุบันจาก Skeleton
    offset = skeleton_data[bone_name]['offset']
    
    # สร้าง 4x4 Translation Matrix จาก offset
    T_offset = np.eye(4)
    T_offset[0, 3] = offset[0]
    T_offset[1, 3] = offset[1]
    T_offset[2, 3] = offset[2]
    
    # 2. ตรวจสอบว่ามีข้อมูล Translation พิเศษจาก Motion Data ไหม (มักจะมีเฉพาะที่ root)
    T_motion = np.eye(4)
    angles = [0.0, 0.0, 0.0] # Default rotation (ไม่หมุน)
    
    if bone_name in motion_data:
        data = motion_data[bone_name]
        # ถ้าเป็น root มักจะมี 6 ค่า (Tx, Ty, Tz, Rx, Ry, Rz)
        if bone_name == 'root' and len(data) >= 6:
            T_motion[0, 3] = data[0]
            T_motion[1, 3] = data[1]
            T_motion[2, 3] = data[2]
            angles = data[3:6]
        else:
            angles = data # เก็บค่าองศาการหมุน
            
    # 3. สร้าง Rotation Matrix (สมมติให้ Order เป็น XYZ ตามมาตรฐานที่พบบ่อย)
    R_rotation = euler_to_matrix(angles, order='XYZ')
    
    # 4. คำนวณ Local Matrix (T_motion มีผลเฉพาะ root ถ้าเป็นกระดูกชิ้นอื่น T_motion คือ Identity Matrix)
    # ลำดับการคูณ: Local = Offset * Translation(Root) * Rotation
    Local_Matrix = T_offset @ T_motion @ R_rotation
    
    # 5. คำนวณ Global Matrix = Parent_Matrix * Local_Matrix
    Global_Matrix = parent_matrix @ Local_Matrix
    
    # 6. สกัดตำแหน่ง (Position X, Y, Z) ออกมาจาก Global Matrix (คอลัมน์สุดท้าย แถว 0,1,2)
    position = Global_Matrix[0:3, 3]
    global_positions[bone_name] = position
    
    # 7. เรียกฟังก์ชันซ้ำ (Recursive) สำหรับลูกๆ ทุกตัวของข้อต่อนี้
    for child in skeleton_data[bone_name]['children']:
        compute_fk(child, Global_Matrix, motion_data, skeleton_data, global_positions)