import numpy as np
import math

def euler_to_matrix(angles, order='XYZ'):
    """
    แปลงค่า Euler Angles (องศา) เป็น 4x4 Rotation Matrix
    angles: List ของค่าการหมุน [Rx, Ry, Rz] หรือน้อยกว่านั้น
    """
    # เติม 0 ให้ครบ 3 ค่า ในกรณีที่ข้อต่อนั้นมี DOF ไม่ถึง 3 แกน (เช่น rtibia มีแค่ 1 ค่า)
    # สมมติฐานแบบง่าย: ถ้ามี 1 ค่าคือ Rx, ถ้ามี 2 ค่าคือ Rx, Rz (พบบ่อยใน foot)
    rad_angles = [0.0, 0.0, 0.0]
    if len(angles) == 3:
        rad_angles = [math.radians(a) for a in angles]
    elif len(angles) == 2:
        rad_angles = [math.radians(angles[0]), 0.0, math.radians(angles[1])]
    elif len(angles) == 1:
        rad_angles = [math.radians(angles[0]), 0.0, 0.0]

    rx, ry, rz = rad_angles

    # Matrix การหมุนรอบแกน X
    Rx = np.array([
        [1, 0, 0, 0],
        [0, math.cos(rx), -math.sin(rx), 0],
        [0, math.sin(rx), math.cos(rx), 0],
        [0, 0, 0, 1]
    ])
    
    # Matrix การหมุนรอบแกน Y
    Ry = np.array([
        [math.cos(ry), 0, math.sin(ry), 0],
        [0, 1, 0, 0],
        [-math.sin(ry), 0, math.cos(ry), 0],
        [0, 0, 0, 1]
    ])
    
    # Matrix การหมุนรอบแกน Z
    Rz = np.array([
        [math.cos(rz), -math.sin(rz), 0, 0],
        [math.sin(rz), math.cos(rz), 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ])
    
    # คูณ Matrix ตามลำดับที่กำหนด (Order)
    if order == 'XYZ':
        R = Rx @ Ry @ Rz
    elif order == 'ZYX':
        R = Rz @ Ry @ Rx
    elif order == 'ZXY':
        R = Rz @ Rx @ Ry
    else:
        R = Rx @ Ry @ Rz # Default
        
    return R