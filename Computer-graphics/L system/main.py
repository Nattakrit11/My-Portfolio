import pygame
import math
import random
import sys

# ========================= CONFIG & TEST CASES =========================
WIDTH, HEIGHT = 800, 600
THRESHOLD = 12.0                # Test Case 1: 8.0 / Test Case 2: 15.0
DT = 0.05                       # ความเร็วการเติบโต
NUM_ATTRACTORS_PER_LEAF = 50    # ความหนาแน่นของลายเส้นใบ
RANDOM_SEED = 42
MAX_BRANCHES = 150              # ป้องกัน explode ตามโจทย์
random.seed(RANDOM_SEED)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("dL-System + SCA Competitive Lab")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 16)

# ========================= DATA STRUCTURE =========================
class BranchNode:
    def __init__(self, pos, angle, symbol='A', length=0.0, age=0.0):
        self.pos = pos
        self.angle = angle
        self.symbol = symbol
        self.length = length
        self.age = age
        self.children = []
        
        self.leaf_veins = None       # เก็บพิกัดเส้นใบที่จะคำนวณด้วย SCA
        self.leaf_attractors = None  # เก็บจุด Attractors ไว้แสดงผลเมื่อกด A

# ========================= TODO 1: SIGMOID GROWTH =========================
def sigmoid_growth(age):
    """คำนวณอัตราการเติบโตแบบ S-Curve ทำให้กิ่งโตเนียนนุ่ม"""
    return 3.0 / (1 + math.exp(-0.6 * (age - 10)))

# ========================= APPLY REWRITE RULE =========================
def apply_rewrite_rule(node):
    """A -> F[+A][-A] (มุม 35 องศา ซ้ายขวา)"""
    node.symbol = 'F'
    end_pos = (node.pos[0] + node.length * math.cos(node.angle),
               node.pos[1] + node.length * math.sin(node.angle))
    
    # กิ่งซ้าย (+35 องศา)
    node.children.append(BranchNode(end_pos, node.angle + math.radians(35), 'A', 0.0, 0.0))
    # กิ่งขวา (-35 องศา)
    node.children.append(BranchNode(end_pos, node.angle - math.radians(35), 'A', 0.0, 0.0))

# ========================= UPDATE SIMULATION =========================
branch_count = 1

def update_simulation(node, dt):
    global branch_count
    
    if branch_count > MAX_BRANCHES:
        return
        
    if node.symbol == 'F':
        node.length += sigmoid_growth(node.age) * dt
        
    node.age += dt
        
    if node.symbol == 'A' and node.age > THRESHOLD:
        apply_rewrite_rule(node)
        branch_count += 2
        
    # *** จุดที่แก้ไข *** # คำนวณหาปลายกิ่งปัจจุบันของโหนดแม่
    current_end = get_end(node) 
    
    for child in node.children:
        # บังคับให้พิกัดเริ่มต้นของลูก ขยับตามปลายกิ่งแม่เสมอ!
        child.pos = current_end 
        update_simulation(child, dt)

# ========================= TODO 2: SCA FOR LEAF VEINS =========================
def generate_sca_veins(petiole, angle):
    """อัลกอริทึม Space Colonization สร้างเส้นใบวิ่งหาจุดอาหาร"""
    attractors = []
    # 1. สร้างจุดดึงดูด (Attractors) ภายในรูปทรงใบไม้
    for _ in range(NUM_ATTRACTORS_PER_LEAF):
        r = random.uniform(30, 130)
        offset = random.gauss(0, 25)
        ax = petiole[0] + r * math.cos(angle) + offset * math.sin(angle)
        ay = petiole[1] + r * math.sin(angle) - offset * math.cos(angle)
        attractors.append((ax, ay))
        
    # เก็บ Attractors เบื้องต้นไว้แสดงผล
    saved_attractors = list(attractors) 
        
    veins = []
    # 2. ลากเส้นใบหลัก (Main Vein) ตรงกลางใบ
    current = petiole
    for i in range(28):
        if not attractors: break
        
        closest = min(attractors, key=lambda p: math.hypot(p[0]-current[0], p[1]-current[1]))
        dist = math.hypot(closest[0]-current[0], closest[1]-current[1])
        if dist < 8: break
        
        dx, dy = (closest[0]-current[0])/dist, (closest[1]-current[1])/dist
        new_pos = (current[0] + dx*9, current[1] + dy*9)
        
        w = 6 if i < 6 else 4 if i < 14 else 2  # ความหนาลดหลั่นกันไป
        veins.append((current, new_pos, w))
        current = new_pos
        attractors.remove(closest) # ลบจุดอาหารที่ถูกเข้าถึงแล้ว
        
    # 3. ลากเส้นใบรอง (Minor Veins) แตกแขนงออกจากเส้นใบหลัก
    for frac in [0.3, 0.5, 0.7, 0.85]:
        main_p = (petiole[0] + frac*(current[0]-petiole[0]), 
                  petiole[1] + frac*(current[1]-petiole[1]))
        for side in [-1, 1]:
            sub = main_p
            for _ in range(9):
                if not attractors: break
                
                closest = min(attractors, key=lambda p: math.hypot(p[0]-sub[0], p[1]-sub[1]))
                dist = math.hypot(closest[0]-sub[0], closest[1]-sub[1])
                if dist < 7: break
                
                dx, dy = (closest[0]-sub[0])/dist, (closest[1]-sub[1])/dist
                new_pos = (sub[0] + dx*6, sub[1] + dy*6)
                
                w = 2 if _ < 4 else 1
                veins.append((sub, new_pos, w))
                sub = new_pos
                attractors.remove(closest)
                
    return veins, saved_attractors

# ========================= DRAWING =========================
def get_end(node):
    return (node.pos[0] + node.length * math.cos(node.angle),
            node.pos[1] + node.length * math.sin(node.angle))

def draw_branch(node, screen, show_attractors=False):
    if node.symbol == 'F' or node.length > 0:
        end = get_end(node)
        thickness = max(2, int(12 - node.age/3))
        pygame.draw.line(screen, (34, 20, 10), node.pos, end, thickness)
        
        # วาดใบไม้เฉพาะปลายกิ่งที่หยุดเติบโตแล้ว
        if len(node.children) == 0 and node.age > 15:
            if node.leaf_veins is None:
                node.leaf_veins, node.leaf_attractors = generate_sca_veins(end, node.angle)
            
            # วาดรูปทรงเรขาคณิตใบไม้ (Polygon สีเขียว)
            leaf_len = 110
            leaf_w = 38
            tip = (end[0] + leaf_len * math.cos(node.angle),
                   end[1] + leaf_len * math.sin(node.angle))
            p2 = (end[0] + leaf_len*0.35*math.cos(node.angle) - leaf_w*math.sin(node.angle),
                  end[1] + leaf_len*0.35*math.sin(node.angle) + leaf_w*math.cos(node.angle))
            p4 = (end[0] + leaf_len*0.35*math.cos(node.angle) + leaf_w*math.sin(node.angle),
                  end[1] + leaf_len*0.35*math.sin(node.angle) - leaf_w*math.cos(node.angle))
                  
            pygame.draw.polygon(screen, (100, 180, 80), [end, p2, tip, p4])
            
            # วาดเส้นลายใบ
            for start, endp, w in node.leaf_veins:
                pygame.draw.line(screen, (20, 40, 20), start, endp, w)
                
            # วาดจุด Attractors ถ้าผู้ใช้กด 'A'
            if show_attractors and node.leaf_attractors:
                for ax, ay in node.leaf_attractors:
                    pygame.draw.circle(screen, (255, 50, 50), (int(ax), int(ay)), 2)
                    
        # ขยับไปวาดกิ่งลูก
        for child in node.children:
            draw_branch(child, screen, show_attractors)

# ========================= MAIN =========================
def main():
    global branch_count
    
    # สร้างรากต้นไม้
    root = BranchNode((400, 550), math.radians(-90), 'F', length=40, age=8)
    root.children.append(BranchNode(get_end(root), math.radians(-90), 'A', 0, 0))
    
    branch_count = 1
    running = True
    paused = False
    show_attractors = False
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused       # กด Space เพื่อหยุด/เล่นต่อ
                if event.key == pygame.K_r:
                    # กด R เพื่อเริ่มใหม่ทั้งหมด
                    root = BranchNode((400, 550), math.radians(-90), 'F', length=40, age=8)
                    root.children.append(BranchNode(get_end(root), math.radians(-90), 'A', 0, 0))
                    branch_count = 1
                if event.key == pygame.K_a:
                    show_attractors = not show_attractors # กด A แสดงจุดดึงดูดฮอร์โมน
                    
        screen.fill((245, 245, 230))
        
        if not paused:
            update_simulation(root, DT)
            
        draw_branch(root, screen, show_attractors)
        
        # วาดข้อความ Info
        info_text = f"THRESHOLD={THRESHOLD} | Branches={branch_count} | {'PAUSED' if paused else 'RUNNING'}"
        info = font.render(info_text, True, (0, 0, 0))
        screen.blit(info, (10, 10))
        
        pygame.display.flip()
        clock.tick(60)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()