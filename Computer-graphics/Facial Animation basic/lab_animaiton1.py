import glfw
from OpenGL.GL import *
import numpy as np
import time
import ctypes

# --- ส่วนที่ 1: OBJ Parser และ Data Structure ---
class MeshData:
    def __init__(self, vertices, normals):
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)

class AdvancedOBJLoader:
    def __init__(self):
        self.vertices = [] # v
        self.normals = []  # vn
        self.texcoords = [] # vt (เผื่อไว้ในอนาคต)
        
        # ข้อมูลสำหรับ VBO (Output สุดท้าย)
        self.out_vertices = []
        self.out_normals = []

    def load(self, filename):
        """อ่านไฟล์ OBJ และแปลงเป็น Flat Array สำหรับ OpenGL"""
        self.vertices = []
        self.normals = []
        self.out_vertices = []
        self.out_normals = []

        try:
            with open(filename, 'r') as f:
                for line in f:
                    if line.startswith('#'): continue # ข้าม Comment
                    
                    values = line.split()
                    if not values: continue
                    
                    prefix = values[0]
                    
                    if prefix == 'v': # Vertex Position
                        self.vertices.append([float(x) for x in values[1:4]])
                    elif prefix == 'vn': # Vertex Normal
                        self.normals.append([float(x) for x in values[1:4]])
                    elif prefix == 'f': # Face Definitions
                        self._process_face(values[1:])
                        
            return np.array(self.out_vertices, dtype=np.float32), \
                   np.array(self.out_normals, dtype=np.float32)

        except FileNotFoundError:
            raise Exception(f"Error: File {filename} not found.")

    def _process_face(self, face_data):
        """
        แตกข้อมูล Face เป็น Vertex รายจุด
        รองรับ format: v, v/vt, v//vn, v/vt/vn
        และรองรับ Triangulation (แปลง Quad เป็น 2 Triangles)
        """
        # เก็บ indices ของจุดในหน้านั้นๆ
        face_vertices = []

        for part in face_data:
            # part อาจเป็น "1/1/1" หรือ "1//1"
            components = part.split('/')
            
            # OBJ Index เริ่มที่ 1 แต่ Python เริ่มที่ 0 จึงต้อง -1
            v_idx = int(components[0]) - 1 
            
            # ดึง Normal Index (ถ้ามี)
            vn_idx = -1
            if len(components) >= 3 and components[2] != '':
                vn_idx = int(components[2]) - 1
            
            face_vertices.append((v_idx, vn_idx))

        # Triangulation: แปลง Polygon ให้เป็น Triangle
        # (เช่น ถ้าเป็น 4 จุด จะถูกผ่าเป็น 3 เหลี่ยม 2 รูป: 0-1-2 และ 0-2-3)
        triangle_indices = []
        for i in range(1, len(face_vertices) - 1):
            triangle_indices.append(face_vertices[0])
            triangle_indices.append(face_vertices[i])
            triangle_indices.append(face_vertices[i+1])

        # สร้าง Flat Data ใส่ out_vertices/out_normals
        for v_idx, vn_idx in triangle_indices:
            # Position
            self.out_vertices.append(self.vertices[v_idx])
            
            # Normal (ถ้าไม่มีในไฟล์ ให้ใส่ Dummy Up Vector)
            if vn_idx >= 0 and vn_idx < len(self.normals):
                self.out_normals.append(self.normals[vn_idx])
            else:
                self.out_normals.append([0.0, 1.0, 0.0])

def load_simple_obj(filename):
    """
    Parser อย่างง่ายสำหรับอ่านไฟล์ OBJ (รองรับ v และ vn)
    หมายเหตุ: เพื่อความง่าย โค้ดนี้สมมติว่าไฟล์มีการเรียง vertex แบบ non-indexed หรือ flatten มาแล้ว
    """
    vertices = []
    normals = []
    
    try:
        with open(filename, 'r') as f:
            for line in f:
                parts = line.split()
                if not parts: continue
                
                if parts[0] == 'v': # Vertex Position
                    vertices.append([float(parts[1]), float(parts[2]), float(parts[3])])
                elif parts[0] == 'vn': # Vertex Normal
                    normals.append([float(parts[1]), float(parts[2]), float(parts[3])])
        
        return MeshData(vertices, normals)
    
    except FileNotFoundError:
        raise Exception(f"File not found: {filename}")

# --- ส่วนที่ 2: Data Validation & Logic ---
def prepare_blend_shape_data(base_path, target_path):
    print("Loading meshes...")
    base_mesh = load_simple_obj(base_path)
    target_mesh = load_simple_obj(target_path)
    
    # Topology Check: กฏเหล็กของ Blend Shape
    if len(base_mesh.vertices) != len(target_mesh.vertices):
        raise ValueError(f"Topology Mismatch: Base has {len(base_mesh.vertices)} vertices, "
                         f"Target has {len(target_mesh.vertices)}. They must be identical.")
    
    print("Topology Verified. Calculating Deltas...")
    
    # Pre-computation: คำนวณ Delta บน CPU ครั้งเดียวพอ
    # Delta = Target - Base
    delta_pos = target_mesh.vertices - base_mesh.vertices
    delta_norm = target_mesh.normals - base_mesh.normals
    
    return base_mesh, delta_pos, delta_norm

def prepare_real_model_data(base_path, target_path):
    loader = AdvancedOBJLoader()
    
    print(f"Loading Base Mesh: {base_path}...")
    base_verts, base_norms = loader.load(base_path)
    
    print(f"Loading Target Mesh: {target_path}...")
    target_verts, target_norms = loader.load(target_path)
    
    # --- Engineering Checkpoint: Topology Consistency ---
    # ตรวจสอบว่าจำนวนจุดหลัง Flatten เท่ากันหรือไม่
    if len(base_verts) != len(target_verts):
        error_msg = (
            f"CRITICAL ERROR: Topology Mismatch!\n"
            f"Base vertices: {len(base_verts)}\n"
            f"Target vertices: {len(target_verts)}\n"
            "Solution: Export both meshes with identical settings and make sure vertex order hasn't changed."
        )
        raise ValueError(error_msg)
        
    print("Topology Verified. Generating Deltas...")
    
    # Pre-computation (GPU Optimization)
    delta_pos = target_verts - base_verts
    delta_norm = target_norms - base_norms
    
    # คืนค่าเป็น MeshData object (ใช้ Class เดิมจากคำตอบที่แล้ว)
    base_mesh_obj = MeshData(base_verts, base_norms)
    
    return base_mesh_obj, delta_pos, delta_norm

# --- ส่วนที่ 3: Shader Code (GLSL) ---
vertex_src = """
#version 330 core
layout(location = 0) in vec3 aPos;       // Base Position
layout(location = 1) in vec3 aNormal;    // Base Normal
layout(location = 2) in vec3 aDeltaPos;  // Delta Position
layout(location = 3) in vec3 aDeltaNorm; // Delta Normal

uniform float weight;
uniform mat4 model;     // Identity for this example
uniform mat4 view;      // Identity for this example
uniform mat4 projection;// Identity for this example

out vec3 Normal;
out vec3 FragPos;

void main() {
    // 1. คำนวณตำแหน่งใหม่ (Linear Interpolation)
    // GPU ทำงานขนานกัน เร็วกว่า CPU loop
    vec3 finalPos = aPos + (aDeltaPos * weight);
    
    // 2. คำนวณนอร์มอลใหม่ (Recalculate Normal)
    vec3 finalNormal = aNormal + (aDeltaNorm * weight);

    gl_Position = vec4(finalPos, 1.0); // Simplified MVP for demo
    FragPos = finalPos;
    
    // Normalize เพื่อความถูกต้องของแสง
    Normal = normalize(finalNormal); 
}
"""

fragment_src = """
#version 330 core
out vec4 FragColor;
in vec3 Normal;
in vec3 FragPos;

void main() {
    // Basic Lighting (เพื่อดูมิติของโมเดล)
    vec3 lightDir = normalize(vec3(0.0, 0.0, 1.0));
    float diff = max(dot(Normal, lightDir), 0.0);
    vec3 diffuse = diff * vec3(1.0, 0.8, 0.6); // สีเนื้อ
    vec3 ambient = vec3(0.3, 0.2, 0.2);
    
    FragColor = vec4(ambient + diffuse, 1.0);
}
"""

def compile_shader(source, shader_type):
    shader = glCreateShader(shader_type)
    glShaderSource(shader, source)
    glCompileShader(shader)
    if not glGetShaderiv(shader, GL_COMPILE_STATUS):
        raise RuntimeError(glGetShaderInfoLog(shader))
    return shader

# --- ส่วนที่ 4: Main Loop ---
def main():
    # 1. Setup OpenGL Context
    if not glfw.init(): return
    window = glfw.create_window(800, 600, "Blend Shape Demo", None, None)
    glfw.make_context_current(window)

    # 2. เตรียมข้อมูล (Mock data หากไม่มีไฟล์จริง)
    # ในการใช้งานจริง ให้เปลี่ยนเป็น path ของไฟล์ .obj
    # base, d_pos, d_norm = prepare_blend_shape_data("neutral.obj", "smile.obj")
    
    # --- Mock Data เพื่อให้โค้ดรันได้ทันทีโดยไม่ต้องมีไฟล์ ---
    # ใน main() ...
    file_neutral = "face_neutral.obj"
    file_smile   = "face_smile.obj"
    # โหลดไฟล์จริง (ต้องมีไฟล์ neutral.obj และ smile.obj ในโฟลเดอร์เดียวกัน)
    # ไฟล์ตัวอย่างหาได้จากเว็บ Free 3D หรือ Export รูปทรงง่ายๆ จาก Blender
    try:
        # สมมติว่ามีไฟล์ชื่อ cube_neutral.obj และ cube_smile.obj
        # ถ้าไม่มี ให้ใช้ Mock Data เดิมไปก่อน หรือสร้างไฟล์ Dummy
        base_mesh, delta_pos, delta_norm = prepare_real_model_data("smile.obj", "normal.obj")
        
    except Exception as e:
        print(e)
        return # จบโปรแกรมถ้าโหลดไฟล์ไม่ได้

    # ... (ส่วนสร้าง VBO และ Loop ทำงานเหมือนเดิมทุกประการ)
    # base_verts = [[-0.5, -0.5, 0], [0.5, -0.5, 0], [0, 0.5, 0]] # สามเหลี่ยมหน้าบึ้ง
    # base_norms = [[0, 0, 1], [0, 0, 1], [0, 0, 1]]
    # target_verts = [[-0.5, -0.4, 0], [0.5, -0.4, 0], [0, 0.5, 0]] # สามเหลี่ยมหน้ายิ้ม (มุมปากยกขึ้น)
    # target_norms = [[0, 0.1, 0.9], [0, 0.1, 0.9], [0, 0, 1]]
    
    # base_mesh = MeshData(base_verts, base_norms)
    # delta_pos = np.array(target_verts) - np.array(base_verts)
    # delta_norm = np.array(target_norms) - np.array(base_norms)
    # -----------------------------------------------------

    # 3. Setup VBOs/VAO
    VAO = glGenVertexArrays(1)
    glBindVertexArray(VAO)

    # Helper function สร้าง VBO
    def store_data_in_attribute_list(attrib_id, data_array):
        vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        glBufferData(GL_ARRAY_BUFFER, data_array.nbytes, data_array, GL_STATIC_DRAW)
        glVertexAttribPointer(attrib_id, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(attrib_id)

    # ส่งข้อมูลเข้า GPU (VRAM)
    store_data_in_attribute_list(0, base_mesh.vertices) # Location 0: Base Pos
    store_data_in_attribute_list(1, base_mesh.normals)  # Location 1: Base Norm
    store_data_in_attribute_list(2, delta_pos)          # Location 2: Delta Pos
    store_data_in_attribute_list(3, delta_norm)         # Location 3: Delta Norm

    # 4. Compile & Link Shaders
    shader_program = glCreateProgram()
    glAttachShader(shader_program, compile_shader(vertex_src, GL_VERTEX_SHADER))
    glAttachShader(shader_program, compile_shader(fragment_src, GL_FRAGMENT_SHADER))
    glLinkProgram(shader_program)
    glUseProgram(shader_program)

    weight_loc = glGetUniformLocation(shader_program, "weight")

    # 5. Render Loop
    weight = 0.0
    while not glfw.window_should_close(window):
        glfw.poll_events()
        
        # User Input Logic: กดขวาเพิ่มยิ้ม, กดซ้ายหน้าบึ้ง
        if glfw.get_key(window, glfw.KEY_RIGHT) == glfw.PRESS:
            weight += 0.01
        if glfw.get_key(window, glfw.KEY_LEFT) == glfw.PRESS:
            weight -= 0.01
        
        # Clamp weight 0.0 - 1.0
        weight = max(0.0, min(weight, 1.0))
        
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        # Update Uniform
        glUniform1f(weight_loc, weight)
        
        # Draw
        glBindVertexArray(VAO)
        glDrawArrays(GL_TRIANGLES, 0, len(base_mesh.vertices))
        
        glfw.swap_buffers(window)
        time.sleep(0.01) # ลดการใช้ CPU

    glfw.terminate()

if __name__ == "__main__":
    main()