import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ==========================================
# 1. Simple OBJ Loader (To preserve N-gons)
# ==========================================
def load_obj(filepath):
    vertices = []
    faces = []
    with open(filepath, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if not parts: continue
            if parts[0] == 'v':
                vertices.append([float(x) for x in parts[1:4]])
            elif parts[0] == 'f':
                # รองรับ N-gon (ดึงเฉพาะ index ของ vertex, ข้าม uv/normal)
                face = [int(p.split('/')[0]) - 1 for p in parts[1:]]
                faces.append(face)
    return np.array(vertices), faces

# ==========================================
# 2. Catmull-Clark Algorithm
# ==========================================
def catmull_clark_subdivision(vertices, faces):
    """
    ทำ 1-Iteration Catmull-Clark Subdivision
    Time Complexity ประมาณ O(|V| + |E| + |F|) [cite: 53, 134]
    """
    num_orig_verts = len(vertices)
    
    # --- Data Structures สำหรับหาเพื่อนบ้าน ---
    # edge_faces: {(v1, v2): [face_idx1, face_idx2]}
    edge_faces = {}
    # vert_faces: {vert_idx: [face_idx1, face_idx2, ...]}
    vert_faces = {i: [] for i in range(num_orig_verts)}
    # vert_edges: {vert_idx: [(v1, v2), ...]}
    vert_edges = {i: [] for i in range(num_orig_verts)}

    for f_idx, face in enumerate(faces):
        n = len(face)
        for i in range(n):
            v1 = face[i]
            v2 = face[(i + 1) % n]
            
            vert_faces[v1].append(f_idx)
            
            edge = tuple(sorted((v1, v2)))
            if edge not in edge_faces:
                edge_faces[edge] = []
            if f_idx not in edge_faces[edge]:
                edge_faces[edge].append(f_idx)
                
            if edge not in vert_edges[v1]: vert_edges[v1].append(edge)
            if edge not in vert_edges[v2]: vert_edges[v2].append(edge)

    # รายการเก็บจุดใหม่
    new_vertices = list(vertices.copy())
    face_point_indices = []
    edge_point_indices = {}

    # --- Step 1: Face Points (F_f) ---
    # F_f = ค่าเฉลี่ยของจุดยอดทั้งหมดในหน้า f [cite: 37, 38]
    for face in faces:
        pts = vertices[face]
        f_pt = pts.mean(axis=0)
        new_vertices.append(f_pt)
        face_point_indices.append(len(new_vertices) - 1)

    # --- Step 2: Edge Points (E_e) ---
    for edge, adj_faces in edge_faces.items():
        v1, v2 = edge
        pt1, pt2 = vertices[v1], vertices[v2]
        
        if len(adj_faces) == 2:
            # Interior Edge: E_e = (v1 + v2 + F_f1 + F_f2) / 4 
            f_pt1 = new_vertices[face_point_indices[adj_faces[0]]]
            f_pt2 = new_vertices[face_point_indices[adj_faces[1]]]
            e_pt = (pt1 + pt2 + f_pt1 + f_pt2) / 4.0
        else:
            # Boundary Edge (Bonus): ใช้จุดกึ่งกลางธรรมดา
            e_pt = (pt1 + pt2) / 2.0
            
        new_vertices.append(e_pt)
        edge_point_indices[edge] = len(new_vertices) - 1

    # --- Step 3: Vertex Points (V'_v) ---
    for v in range(num_orig_verts):
        adj_faces = vert_faces[v]
        adj_edges = vert_edges[v]
        n = len(adj_faces) # Valence [cite: 27]
        
        # ตรวจสอบว่าเป็น Boundary Vertex หรือไม่
        is_boundary = any(len(edge_faces[e]) == 1 for e in adj_edges)
        
        if not is_boundary and n > 0:
            # Interior Vertex: V'_v = (F_avg + 2*E_avg + (n-3)*v) / n [cite: 44, 50]
            f_pts = np.array([new_vertices[face_point_indices[f]] for f in adj_faces])
            f_avg = f_pts.mean(axis=0)
            
            e_midpoints = np.array([(vertices[e[0]] + vertices[e[1]]) / 2.0 for e in adj_edges])
            e_avg = e_midpoints.mean(axis=0)
            
            new_v_pt = (f_avg + 2.0 * e_avg + (n - 3.0) * vertices[v]) / n
            new_vertices[v] = new_v_pt
        elif is_boundary:
            # Boundary Vertex (Bonus): อัปเดตตามกฎ B-spline Curve
            bound_edges = [e for e in adj_edges if len(edge_faces[e]) == 1]
            if len(bound_edges) == 2:
                # หาจุดปลายอีกด้านของ boundary edge ทั้งสองเส้น
                other1 = bound_edges[0][0] if bound_edges[0][1] == v else bound_edges[0][1]
                other2 = bound_edges[1][0] if bound_edges[1][1] == v else bound_edges[1][1]
                new_v_pt = 0.75 * vertices[v] + 0.125 * vertices[other1] + 0.125 * vertices[other2]
                new_vertices[v] = new_v_pt

    # --- Step 4: Reconnect Topology ---
    # แต่ละ Face เดิม (n-gon) จะถูกแทนด้วย n quads ใหม่ [cite: 98, 99]
    new_faces = []
    for f_idx, face in enumerate(faces):
        n = len(face)
        f_pt_idx = face_point_indices[f_idx]
        
        for i in range(n):
            v_curr = face[i]
            v_prev = face[(i - 1) % n]
            v_next = face[(i + 1) % n]
            
            edge_prev = tuple(sorted((v_prev, v_curr)))
            edge_next = tuple(sorted((v_curr, v_next)))
            
            e_pt_prev = edge_point_indices[edge_prev]
            e_pt_next = edge_point_indices[edge_next]
            
            # สร้าง Quad ใหม่ [cite: 100, 105]
            quad = [v_curr, e_pt_next, f_pt_idx, e_pt_prev]
            new_faces.append(quad)

    return np.array(new_vertices), new_faces

# ==========================================
# 3. Visualization (Matplotlib 3D)
# ==========================================
def plot_wireframe(vertices, faces, title):
    fig = plt.figure(figsize=(8, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # แปลง indices เป็นพิกัด 3D
    polygons = [[vertices[idx] for idx in face] for face in faces]
    
    collection = Poly3DCollection(polygons, facecolors='cyan', linewidths=0.5, edgecolors='k', alpha=0.5)
    ax.add_collection3d(collection)
    
    # ปรับมุมกล้องและสเกล
    all_pts = np.vstack(vertices)
    ax.set_xlim(all_pts[:,0].min(), all_pts[:,0].max())
    ax.set_ylim(all_pts[:,1].min(), all_pts[:,1].max())
    ax.set_zlim(all_pts[:,2].min(), all_pts[:,2].max())
    ax.set_title(title)
    ax.axis('off')
    plt.show()

# ==========================================
# Main Execution
# ==========================================
if __name__ == "__main__":
    # เปลี่ยนชื่อไฟล์ให้ตรงกับโมเดลของคุณ
    obj_file = "cube.obj" # แนะนำให้เริ่มเทสจากไฟล์กล่องที่มีแค่ 6 หน้า
    
    try:
        orig_verts, orig_faces = load_obj(obj_file)
        print(f"Loaded {obj_file}: {len(orig_verts)} Vertices, {len(orig_faces)} Faces")
        
        # แสดงผลก่อนทำ Subdivision
        plot_wireframe(orig_verts, orig_faces, "Original Mesh")
        
        # ทำ 1 Iteration
        new_verts, new_faces = catmull_clark_subdivision(orig_verts, orig_faces)
        print(f"After 1 Iteration: {len(new_verts)} Vertices, {len(new_faces)} Faces")
        
        # แสดงผลหลังทำ Subdivision
        plot_wireframe(new_verts, new_faces, "After 1 Catmull-Clark Iteration")
        
    except FileNotFoundError:
        print(f"ไม่พบไฟล์ {obj_file} กรุณาตรวจสอบพาธไฟล์อีกครั้ง")