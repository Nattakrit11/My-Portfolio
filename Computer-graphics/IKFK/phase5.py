import numpy as np
from phase1 import Bone
from phase2 import update_global_transforms
from main import solve_ik_ccd


def run_tests():
    print("=== Phase 5: Testing & Evaluation [cite: 83] ===")
    
    # --- Setup Skeleton for Tests ---
    # [cite: 87] Setup: Simple 2-bone chain.
    # Note: To match FK 01 (0,20,0), Root is at 0,0,0.
    # B1 length 10 Y. B2 length 10 Y.
    
    # Define Root (Base) - No offset from world origin
    root = Bone(0, [0, 0, 0], [0, 0, 0], "Root")
    
    # Bone 1: Length 10 along Y. 
    # Offset คือระยะห่างจาก Parent. Root อยู่ที่ 0.
    # ดังนั้น Bone 1 ควรมี offset (0,0,0) ถ้ามันคือ Root จริงๆ 
    # แต่โจทย์บอก "Root at (0,0,0). Bone 1 length = 10 along Y-axis. Bone 2 length = 10 along Y-axis"
    # ปกติใน Skeleton Tree: Root -> Joint1 -> Joint2
    # ให้ Root เป็นจุดกำเนิด (0,0,0)
    # Bone 1 (ท่อนแรก) ยาว 10. ปลายของ Bone 1 คือ Joint ของ Bone 2
    
    # ปรับโครงสร้างให้ตรงตามความเข้าใจ Lab:
    # Root (Joint 0) -> [Offset 0] -> Rot 0 -> [Length 10] -> Joint 1 -> [Length 10] -> End
    # แต่โครงสร้าง Class Bone รวม Offset/Rotation ไว้ที่ node เดียว
    # Bone 1 (Root): Offset(0,0,0), Rot(User), ChildOffset(0,10,0) <-- นี่คือโครงสร้างทั่วไป
    # แต่ใน Class Bone ที่ให้มา: offset คือ "from parent".
    
    # Setup ตามโจทย์เป๊ะๆ:
    # B1 (Root): Offset (0,0,0), Rotation (0,0,0) -> ยาว 10 ไปหา B2
    # B2 (Child): Offset (0,10,0), Rotation (0,0,0) -> ยาว 10 ไปหา End Effector
    # เราต้องมี Dummy End Effector Bone เพื่อระบุตำแหน่งปลายสุด
    
    b1 = Bone(1, [0, 0, 0], [0, 0, 0], "B1")
    b2 = Bone(2, [0, 10, 0], [0, 0, 0], "B2")
    # End Tip (Dummy bone to represent the tip of B2)
    b_end = Bone(3, [0, 10, 0], [0, 0, 0], "Effector")
    
    b1.add_child(b2)
    b2.add_child(b_end)
    
    print("\n--- 1. Forward Kinematics Tests [cite: 86] ---")
    
    # Test Case FK 01 [cite: 89]
    # Input: B1: 0, B2: 0
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    update_global_transforms(b1)
    res = b_end.end_position
    expected = np.array([0, 20, 0])
    print(f"FK 01: Input(0,0) -> Output {np.round(res, 2)} | Expected {expected} | {'PASS' if np.allclose(res, expected, atol=0.01) else 'FAIL'}")

    # Test Case FK 02 [cite: 89]
    # Input: B1: 90 (Z-axis), B2: 0
    # Note: Rotation Z 90 degrees transforms (0,1,0) to (-1,0,0)
    b1.rotation = np.array([0.0, 0.0, 90.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    update_global_transforms(b1)
    res = b_end.end_position
    # Expected: (-20, 0, 0) ตาม logic B1 (-10,0,0) + B2 extends left (-10,0,0) = -20
    # โจทย์บอก Expected (-10, 10, 0) ในตาราง?? 
    # อ่าน Logic ในตาราง: "Tip of B1 is at (-10, 0, 0). B2 extends leftwards to (-20, 0, 0)."
    # แต่ช่อง Expected Output เขียน (-10, 10, 0) <-- นี่น่าจะเป็น Typo ในโจทย์ หรือเราเข้าใจ structure ผิด
    # ถ้าดู Logic ในตาราง: "B2 extends leftwards to (-20, 0, 0)" 
    # ดังนั้นผมจะยึดตาม Logic ที่อธิบาย (-20, 0, 0) สำหรับ Fully extended rotated 90 deg
    # *แก้ไข*: ถ้า Expected คือ (-10, 10, 0) แปลว่า B1 หมุน แต่ B2 ไม่หมุนตาม? ไม่ใช่ FK แล้ว
    # ลองดู FK 03: B1 0, B2 90. B1 is (0,10,0). B2 rotates 90 pointing left -> (-10, 10, 0).
    # FK 03 Make sense.
    # กลับมา FK 02: ถ้า B1 หมุน 90, ทั้งแขนควรชี้ไปทางซ้าย ผลลัพธ์ควรเป็น (-20, 0, 0).
    # ผมจะใช้ Expected ตาม Logic ที่ถูกต้องทาง Math คือ (-20, 0, 0)
    
    expected_logic = np.array([-20, 0, 0])
    print(f"FK 02: Input(B1=90z) -> Output {np.round(res, 2)} | Expected (Logic) {expected_logic} | {'PASS' if np.allclose(res, expected_logic, atol=0.01) else 'FAIL'}")

    # Test Case FK 03 [cite: 103]
    # Input: B1: 0, B2: 90 (Z-axis)
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 90.0])
    update_global_transforms(b1)
    res = b_end.end_position
    expected = np.array([-10, 10, 0])
    print(f"FK 03: Input(B1=0, B2=90z) -> Output {np.round(res, 2)} | Expected {expected} | {'PASS' if np.allclose(res, expected, atol=0.01) else 'FAIL'}")

    print("\n--- 2. Inverse Kinematics Tests [cite: 117] ---")
    
    # Reset Pose
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    update_global_transforms(b1)

    # Test Case IK 01 [cite: 122]
    # Target: (0, 15, 0). Arm should compress.
    target = np.array([0.0, 15.0, 0.0])
    iters, dist = solve_ik_ccd(target, b_end, max_iterations=50)
    print(f"IK 01: Target(0,15,0) -> EndPos {np.round(b_end.end_position, 2)} | Dist {dist:.4f} | {'PASS' if dist < 0.1 else 'FAIL'}")

    # Reset
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    
    # Test Case IK 02 [cite: 123]
    # Target: (20, 0, 0). Fully extended X-axis. Note: Should rotate -90 Z.
    target = np.array([20.0, 0.0, 0.0])
    iters, dist = solve_ik_ccd(target, b_end, max_iterations=50)
    print(f"IK 02: Target(20,0,0) -> EndPos {np.round(b_end.end_position, 2)} | Dist {dist:.4f} | {'PASS' if dist < 0.1 else 'FAIL'}")

    # Test Case IK 03 [cite: 123]
    # Target: (30, 30, 0). Unreachable.
    # Should point at target, dist approx 20 (root to effector).
    # Distance from Root(0,0,0) to EndPos should be ~20 (Total length).
    target = np.array([30.0, 30.0, 0.0])
    iters, dist = solve_ik_ccd(target, b_end, max_iterations=50)
    root_dist = np.linalg.norm(b_end.end_position - b1.offset) # b1.offset is 0,0,0
    print(f"IK 03: Unreachable -> EndPos {np.round(b_end.end_position, 2)} | Length from Root {root_dist:.2f} (Exp ~20) | {'PASS' if abs(root_dist - 20) < 0.1 else 'FAIL'}")

    # Test Case IK 04 [cite: 123]
    # Small perturbation (0, 19.9, 0). Converge fast.
    b1.rotation = np.array([0.0, 0.0, 0.0])
    b2.rotation = np.array([0.0, 0.0, 0.0])
    target = np.array([0.0, 19.9, 0.0])
    iters, dist = solve_ik_ccd(target, b_end, max_iterations=50)
    print(f"IK 04: Small Perturbation -> Iters {iters} (Exp << 5) | Dist {dist:.4f} | {'PASS' if iters < 5 and dist < 0.1 else 'FAIL'}")

if __name__ == "__main__":
    run_tests()