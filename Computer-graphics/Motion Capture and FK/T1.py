import numpy as np

def load_asf(file_path, target_bones=None):
    """
    อ่านไฟล์ .asf และสร้าง Skeleton Dictionary (เฉพาะข้อต่อที่สนใจ)
    """
    skeleton = {}
    
    # กำหนดค่า root ไว้ล่วงหน้า เพราะในไฟล์ .asf ส่วนของ root จะแยกออกไปต่างหาก
    skeleton['root'] = {'offset': np.array([0.0, 0.0, 0.0]), 'children': []}
    
    with open(file_path, 'r') as f:
        lines = f.readlines()
        
    # 1. อ่านข้อมูล Direction และ Length ของแต่ละข้อต่อ
    in_bonedata = False
    current_bone = None
    direction = np.zeros(3)
    length = 0.0
    
    for line in lines:
        line = line.strip()
        if line == ':bonedata':
            in_bonedata = True
            continue
        if line == ':hierarchy':
            in_bonedata = False
            continue
            
        if in_bonedata:
            if line.startswith('name '):
                current_bone = line.split()[1]
            elif line.startswith('direction '):
                direction = np.array([float(x) for x in line.split()[1:4]])
            elif line.startswith('length '):
                length = float(line.split()[1])
            elif line == 'end':
                if current_bone:
                    # คำนวณ Local Offset = direction * length
                    skeleton[current_bone] = {
                        'offset': direction * length,
                        'children': []
                    }
                current_bone = None

    # 2. อ่านข้อมูล Hierarchy (Parent-Child)
    in_hierarchy = False
    for line in lines:
        line = line.strip()
        if line == ':hierarchy':
            in_hierarchy = True
            continue
        
        if in_hierarchy:
            if line == 'begin': continue
            if line == 'end': break
            
            parts = line.split()
            if len(parts) >= 2:
                parent = parts[0]
                children = parts[1:]
                if parent in skeleton:
                    skeleton[parent]['children'] = children
                    
    # 3. กรองข้อมูลเอาเฉพาะขาขวา (Lower Body - Right Leg) ตามที่เราสนใจ
    if target_bones:
        filtered_skeleton = {k: v for k, v in skeleton.items() if k in target_bones}
        # ตัด children ตัวที่ไม่ได้อยู่ใน target_bones ออกไป
        for k in filtered_skeleton:
            filtered_skeleton[k]['children'] = [c for c in filtered_skeleton[k]['children'] if c in target_bones]
        return filtered_skeleton
        
    return skeleton


def load_motion_frames(file_path, target_skeleton):
    """
    อ่านไฟล์ .amc และคืนค่าเป็น List ของ Dictionary โดยแต่ละ Index คือ 1 เฟรม
    """
    frames = []
    current_frame_data = {}
    
    with open(file_path, 'r') as f:
        lines = f.readlines()
        
    for line in lines:
        line = line.strip()
        # ข้ามบรรทัดว่าง หรือบรรทัด Header (ขึ้นต้นด้วย # หรือ :)
        if not line or line.startswith('#') or line.startswith(':'):
            continue
            
        tokens = line.split()
        bone_name = tokens[0]
        
        # ถ้าบรรทัดนั้นมีแค่ตัวเลข หมายความว่ากำลังขึ้นเฟรมใหม่
        if len(tokens) == 1 and bone_name.isdigit():
            # ถ้ามีข้อมูลเฟรมเก่าอยู่ ให้เก็บเข้า List ก่อน
            if current_frame_data:
                frames.append(current_frame_data)
            current_frame_data = {} # ล้างข้อมูลเตรียมรับเฟรมใหม่
        else:
            # เก็บข้อมูลเฉพาะข้อต่อที่เรามีใน Skeleton
            if bone_name in target_skeleton:
                values = [float(x) for x in tokens[1:]]
                current_frame_data[bone_name] = values
                
    # อย่าลืมเก็บเฟรมสุดท้ายเข้า List
    if current_frame_data:
        frames.append(current_frame_data)
        
    return frames