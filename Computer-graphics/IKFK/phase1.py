import numpy as np
import math
import copy

# --- Helper Math Functions ---

def degrees_to_radians(deg):
    return deg * (np.pi / 180.0)

def radians_to_degrees(rad):
    return rad * (180.0 / np.pi)

def get_translation_matrix(v):
    """สร้าง Translation Matrix 4x4"""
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
    """
    แปลง Euler Angles เป็น Rotation Matrix
    Order: Rz * Ry * Rx (ตาม )
    """
    Mz = get_rotation_matrix_z(rz)
    My = get_rotation_matrix_y(ry)
    Mx = get_rotation_matrix_x(rx)
    return Mz @ My @ Mx

def matrix_to_euler(R):
    """
    แปลง Rotation Matrix กลับเป็น Euler Angles (XYZ convention)
    ใช้สำหรับอัปเดตค่ามุมหลังจากคำนวณ CCD
    """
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

# --- Class Structure [cite: 14-39] ---

class Bone:
    def __init__(self, id, offset, rotation, name="Bone"):
        self.id = id
        self.name = name
        self.parent = None # [cite: 18]
        self.children = [] # [cite: 20]
        
        self.offset = np.array(offset, dtype=float) # [cite: 23] Length/Direction from parent
        self.rotation = np.array(rotation, dtype=float) # [cite: 27] Current Euler angles (degrees)
        
        self.global_transform = np.identity(4) # [cite: 32] To be computed
        self.end_position = np.zeros(3) # [cite: 35] To be computed
        
        # Constraints [cite: 80]
        self.constraints = None # Format: {'x': (min, max), 'y': (min, max), 'z': (min, max)}

    def add_child(self, child_bone):
        child_bone.parent = self
        self.children.append(child_bone)