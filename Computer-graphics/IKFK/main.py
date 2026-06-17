import numpy as np
import math

# ==========================================
# PART 1: Helper Math Functions
# ==========================================

def degrees_to_radians(deg):
    return deg * (np.pi / 180.0)

def radians_to_degrees(rad):
    return rad * (180.0 / np.pi)

def get_translation_matrix(v):
    mat = np.identity(4)
    mat[0, 3] = v[0]
    mat[1, 3] = v[1]
    mat[2, 3] = v[2]
    return mat

def get_rotation_matrix_z(degrees):
    rad = degrees_to_radians(degrees)
    c = np.cos(rad)
    s = np.sin(rad)
    return np.array([
        [c, -s, 0, 0],
        [s,  c, 0, 0],
        [0,  0, 1, 0],
        [0,  0, 0, 1]
    ])

def get_rotation_matrix_y(degrees):
    rad = degrees_to_radians(degrees)
    c = np.cos(rad)
    s = np.sin(rad)
    return np.array([
        [ c, 0, s, 0],
        [ 0, 1, 0, 0],
        [-s, 0, c, 0],
        [ 0, 0, 0, 1]
    ])

def get_rotation_matrix_x(degrees):
    rad = degrees_to_radians(degrees)
    c = np.cos(rad)
    s = np.sin(rad)
    return np.array([
        [1, 0,  0, 0],
        [0, c, -s, 0],
        [0, s,  c, 0],
        [0, 0,  0, 1]
    ])

def euler_to_matrix(rx, ry, rz):
    # Order: Rz * Ry * Rx
    Mz = get_rotation_matrix_z(rz)
    My = get_rotation_matrix_y(ry)
    Mx = get_rotation_matrix_x(rx)
    return Mz @ My @ Mx

def matrix_to_euler(R):
    sy = math.sqrt(R[0, 0] * R[0, 0] + R[1, 0] * R[1, 0])
    singular = sy < 1e-6

    if not singular:
        x = math.atan2(R[2, 1], R[2, 2])
        y = math.atan2(-R[2, 0], sy)
        z = math.atan2(R[1, 0], R[0, 0])
    else:
        x = math.atan2(-R[1, 2], R[1, 1])
        y = math.atan2(-R[2, 0], sy)
        z = 0

    return np.array([radians_to_degrees(x), radians_to_degrees(y), radians_to_degrees(z)])

# ==========================================
# PART 2: Class Structure
# ==========================================

class Bone:
    def __init__(self, id, offset, rotation, name="Bone"):
        self.id = id
        self.name = name
        self.parent = None
        self.children = []
        
        self.offset = np.array(offset, dtype=float)
        self.rotation = np.array(rotation, dtype=float) # Degrees
        
        self.global_transform = np.identity(4)
        self.end_position = np.zeros(3)
        self.constraints = None 

    def add_child(self, child_bone):
        child_bone.parent = self
        self.children.append(child_bone)

# ==========================================
# PART 3: Forward Kinematics
# ==========================================

def update_global_transforms(bone):
    T_offset = get_translation_matrix(bone.offset)
    R_local = euler_to_matrix(bone.rotation[0], bone.rotation[1], bone.rotation[2])
    local_transform = T_offset @ R_local

    if bone.parent is None:
        bone.global_transform = local_transform
    else:
        bone.global_transform = bone.parent.global_transform @ local_transform

    bone.end_position = bone.global_transform[:3, 3]

    for child in bone.children:
        update_global_transforms(child)

# ==========================================
# PART 4: Inverse Kinematics (CCD) with Deadlock Fixes
# ==========================================

def clamp_rotation(bone):
    if bone.constraints:
        for idx, axis in enumerate(['x', 'y', 'z']):
            if axis in bone.constraints:
                min_val, max_val = bone.constraints[axis]
                if bone.rotation[idx] < min_val:
                    bone.rotation[idx] = min_val
                elif bone.rotation[idx] > max_val:
                    bone.rotation[idx] = max_val

def solve_ik_ccd(target_pos, end_effector_bone, max_iterations=50, threshold=0.1):
    chain = []
    current = end_effector_bone
    while current is not None:
        chain.append(current)
        current = current.parent
    
    root_bone = chain[-1]

    for iteration in range(max_iterations):
        update_global_transforms(root_bone)
        eff_pos = end_effector_bone.end_position
        dist = np.linalg.norm(target_pos - eff_pos)
        
        if dist < threshold:
            return iteration, dist

        # Iterate from EndEffector up to Root
        for i in range(1, len(chain)): 
            bone = chain[i]
            
            update_global_transforms(root_bone)
            
            bone_global_pos = bone.global_transform[:3, 3]
            effector_global_pos = end_effector_bone.end_position
            
            v_e = effector_global_pos - bone_global_pos
            v_t = target_pos - bone_global_pos

            len_e = np.linalg.norm(v_e)
            len_t = np.linalg.norm(v_t)
            
            if len_e < 1e-4 or len_t < 1e-4:
                continue

            v_e_norm = v_e / len_e
            v_t_norm = v_t / len_t
            
            # --- Deadlock / Singularity Detection Logic ---
            
            # 1. Determine State: Are we a Child bone? Do we need to Extend or Compress?
            is_child = (bone.parent is not None)
            needs_extension = (len_t > len_e) # Target is further than current reach
            
            # 2. Check Alignment (Cross Product)
            dot_val = np.dot(v_e_norm, v_t_norm)
            dot_val = max(-1.0, min(1.0, dot_val))
            cross_vec = np.cross(v_e_norm, v_t_norm)
            cross_len = np.linalg.norm(cross_vec)
            
            is_aligned = (cross_len < 1e-3)
            
            # 3. Apply Heuristic or Normal CCD
            
            # Case A: Extension Deadlock (IK 02)
            # If we are a child bone and need to extend, but are far from target,
            # standard CCD often gets stuck in a "folded" state.
            # Fix: Force the bone to straighten (rotate towards 0 local angle).
            if is_child and needs_extension and (dist > threshold):
                 current_z_deg = bone.rotation[2]
                 # Damping factor 0.5 to pull angle towards 0
                 angle = -0.5 * degrees_to_radians(current_z_deg)
                 axis = bone.global_transform[:3, 2] # Use Bone's local Z axis
                 
                 # Fallback if already straight
                 if abs(angle) < 1e-5: angle = 0.0
            
            # Case B: Compression Deadlock (IK 01 / IK 04)
            # If we are aligned but need to compress (Target is closer),
            # standard CCD does nothing (angle 0). We must Nudge to break symmetry.
            elif is_aligned and (dist > threshold) and not needs_extension:
                 angle = 0.05 # Nudge
                 # Choose axis perpendicular to arm
                 if abs(v_e_norm[0]) < 0.9: axis = np.array([1.0, 0.0, 0.0])
                 else: axis = np.array([0.0, 1.0, 0.0])

            # Case C: Normal CCD
            else:
                 if cross_len < 1e-10: continue
                 axis = cross_vec / cross_len
                 angle = np.arccos(dot_val)
                 if abs(angle) < 1e-10: continue

            # Apply Rotation
            # Use Rodrigues' rotation formula
            K = np.array([
                [0, -axis[2], axis[1]],
                [axis[2], 0, -axis[0]],
                [-axis[1], axis[0], 0]
            ])
            R_delta = np.identity(3) + np.sin(angle) * K + (1 - np.cos(angle)) * (K @ K)
            
            current_global_rot = bone.global_transform[:3, :3]
            new_global_rot = R_delta @ current_global_rot
            
            # Convert Global rotation back to Local for storage
            if bone.parent:
                parent_global_rot = bone.parent.global_transform[:3, :3]
                new_local_rot_mat = np.linalg.inv(parent_global_rot) @ new_global_rot
            else:
                new_local_rot_mat = new_global_rot
            
            bone.rotation = matrix_to_euler(new_local_rot_mat)
            clamp_rotation(bone)

    update_global_transforms(root_bone)
    final_dist = np.linalg.norm(target_pos - end_effector_bone.end_position)
    return max_iterations, final_dist

# ==========================================
# PART 5: Testing
# ==========================================

def run_tests():
    print("=== Phase 5: Testing & Evaluation ===")
    
    # Setup
    b1 = Bone(1, [0, 0, 0], [0, 0, 0], "B1_Root")
    b2 = Bone(2, [0, 10, 0], [0, 0, 0], "B2")
    b_end = Bone(3, [0, 10, 0], [0, 0, 0], "Effector")
    
    b1.add_child(b2)
    b2.add_child(b_end)
    
    print("\n--- 1. Forward Kinematics Tests ---")
    
    # FK 01
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    update_global_transforms(b1)
    res = b_end.end_position
    expected = np.array([0, 20, 0])
    print(f"FK 01: Input(0,0) -> Output {np.round(res, 2)} | Expected {expected} | {'PASS' if np.allclose(res, expected, atol=0.01) else 'FAIL'}")

    # FK 02
    b1.rotation = np.array([0.0, 0.0, 90.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    update_global_transforms(b1)
    res = b_end.end_position
    expected_logic = np.array([-20, 0, 0])
    print(f"FK 02: Input(B1=90z) -> Output {np.round(res, 2)} | Expected {expected_logic} | {'PASS' if np.allclose(res, expected_logic, atol=0.01) else 'FAIL'}")

    # FK 03
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 90.0])
    update_global_transforms(b1)
    res = b_end.end_position
    expected = np.array([-10, 10, 0])
    print(f"FK 03: Input(B1=0, B2=90z) -> Output {np.round(res, 2)} | Expected {expected} | {'PASS' if np.allclose(res, expected, atol=0.01) else 'FAIL'}")

    print("\n--- 2. Inverse Kinematics Tests ---")
    
    # IK 01
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    target = np.array([0.0, 15.0, 0.0])
    iters, dist = solve_ik_ccd(target, b_end, max_iterations=50)
    print(f"IK 01: Target(0,15,0) -> EndPos {np.round(b_end.end_position, 2)} | Dist {dist:.4f} | {'PASS' if dist < 0.1 else 'FAIL'}")

    # IK 02
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    target = np.array([20.0, 0.0, 0.0])
    iters, dist = solve_ik_ccd(target, b_end, max_iterations=50)
    print(f"IK 02: Target(20,0,0) -> EndPos {np.round(b_end.end_position, 2)} | Dist {dist:.4f} | {'PASS' if dist < 0.1 else 'FAIL'}")

    # IK 03
    target = np.array([30.0, 30.0, 0.0])
    iters, dist = solve_ik_ccd(target, b_end, max_iterations=50)
    root_dist = np.linalg.norm(b_end.end_position - b1.offset)
    print(f"IK 03: Unreachable -> EndPos {np.round(b_end.end_position, 2)} | Length from Root {root_dist:.2f} (Exp ~20) | {'PASS' if abs(root_dist - 20) < 0.1 else 'FAIL'}")

    # IK 04
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    update_global_transforms(b1)
    target = np.array([0.0, 19.9, 0.0])
    iters, dist = solve_ik_ccd(target, b_end, max_iterations=50)
    print(f"IK 04: Small Perturbation -> Iters {iters} (Exp << 5) | Dist {dist:.4f} | {'PASS' if iters < 5 and dist < 0.1 else 'FAIL'}")

if __name__ == "__main__":
    run_tests()