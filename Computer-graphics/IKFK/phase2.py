from phase1 import euler_to_matrix, get_translation_matrix


def update_global_transforms(bone):
    # [cite: 46-51] Math: M_i = M_parent * T_offset * R_local
    
    # 1. คำนวณ Local Transform Matrix
    # T_offset
    T_offset = get_translation_matrix(bone.offset)
    # R_local [cite: 51]
    R_local = euler_to_matrix(bone.rotation[0], bone.rotation[1], bone.rotation[2])
    
    local_transform = T_offset @ R_local

    # 2. คำนวณ Global Transform [cite: 54-58]
    if bone.parent is None:
        # Root bone: Assume offset acts as world position
        bone.global_transform = local_transform
    else:
        # Child bone: Parent Global * Local
        bone.global_transform = bone.parent.global_transform @ local_transform

    # 3. Extract final position [cite: 59-60]
    # ตำแหน่งของ joint คือ (0,0,0) ใน local space ของตัวเอง แต่ถ้าจะเอา "ปลาย" กระดูก
    # ใน Lab นี้มักจะมองว่า Joint ปัจจุบันคือจุดเริ่ม และลูกคือจุดปลาย 
    # แต่เพื่อความง่ายในการหา End Effector เราจะดึงค่า translation จาก matrix ของตัวเองคือตำแหน่ง joint
    bone.end_position = bone.global_transform[:3, 3]

    # 4. Recursive update children
    for child in bone.children:
        update_global_transforms(child)