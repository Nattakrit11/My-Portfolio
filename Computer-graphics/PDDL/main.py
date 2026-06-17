import pygame
import numpy as np
import random
import math

# ==========================================
# 1. SETUP & CONFIGURATION
# ==========================================
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Museum Heist: AI Motion Pipeline")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 16)

# พิกัดสถานที่ต่างๆ
LOCATIONS = {
    'backdoor': np.array([400.0, 500.0]),
    'lobby': np.array([400.0, 300.0]),
    'vault': np.array([400.0, 100.0])
}

# ==========================================
# 2. BOIDS (CROWD BEHAVIOR) - นักท่องเที่ยว
# ==========================================
class Boid:
    def __init__(self):
        # สุ่มเกิดในระยะ Lobby
        self.pos = np.array([random.uniform(200, 600), random.uniform(200, 400)])
        self.vel = np.array([random.uniform(-1, 1), random.uniform(-1, 1)])
        self.vel = (self.vel / np.linalg.norm(self.vel)) * 2.0
        self.acc = np.array([0.0, 0.0])
        self.max_speed = 2.0
        self.max_force = 0.05

    def apply_force(self, force):
        self.acc += force

    def update(self):
        self.vel += self.acc
        speed = np.linalg.norm(self.vel)
        if speed > self.max_speed:
            self.vel = (self.vel / speed) * self.max_speed
        self.pos += self.vel
        self.acc *= 0

        # ขัง Boids ให้อยู่แต่ในบริเวณ Lobby (y: 200 ถึง 400)
        if self.pos[0] < 150: self.vel[0] *= -1; self.pos[0] = 150
        if self.pos[0] > 650: self.vel[0] *= -1; self.pos[0] = 650
        if self.pos[1] < 200: self.vel[1] *= -1; self.pos[1] = 200
        if self.pos[1] > 400: self.vel[1] *= -1; self.pos[1] = 400

    def flock(self, boids, lupin):
        # 1. Separation จากคนอื่น
        sep_force = np.array([0.0, 0.0])
        count = 0
        for other in boids:
            if other != self:
                dist = np.linalg.norm(self.pos - other.pos)
                if 0 < dist < 25.0:
                    diff = self.pos - other.pos
                    sep_force += diff / (dist * dist)
                    count += 1
        if count > 0:
            sep_force /= count
            self.apply_force(sep_force * 0.1)

        # 2. Separation จากโจร (หลีกทางให้โจรเบียด)
        dist_to_lupin = np.linalg.norm(self.pos - lupin.pos)
        if dist_to_lupin < 60.0 and lupin.state == "DASHING":
            flee_dir = self.pos - lupin.pos
            self.apply_force((flee_dir / dist_to_lupin) * 0.5)

# ==========================================
# 3. PROTAGONIST (FSM + KINEMATICS) - ลูแปง
# ==========================================
# ==========================================
# 3. PROTAGONIST (FSM + KINEMATICS) - ลูแปง
# ==========================================
class Lupin:
    def __init__(self):
        self.pos = LOCATIONS['backdoor'].copy()
        self.vel = np.array([0.0, 0.0])
        
        # 1. เปลี่ยนมาใช้วิธีเรียกฟังก์ชันอ่านไฟล์ plan.txt แทนการพิมพ์ข้อมูลตรงๆ (Hardcode)
        self.plan = self.read_plan_file("plan.txt")
        
        self.step = 0
        self.load_step()
        self.timer = 0
        self.has_diamond = False

    def read_plan_file(self, filename):
        # ฟังก์ชันสอนให้ Python อ่านไฟล์และแปลความหมาย PDDL
        parsed_plan = []
        try:
            with open(filename, 'r') as file:
                lines = file.readlines()
                for i in range(len(lines)):
                    if ":action" in lines[i]:
                        action_name = lines[i].strip().split()[1]
                        
                        # แปลงพารามิเตอร์เป็น List เพื่อให้อ่านง่ายขึ้น
                        params = lines[i+1].replace("(", "").replace(")", "").split()
                        
                        # แปลงชื่อ Action เป็นสถานะของ FSM และกำหนดเป้าหมายให้ถูกต้อง
                        if action_name == "dash-through-crowd":
                            target = params[3] # ตำแหน่งเป้าหมายคือคำที่ 4
                            parsed_plan.append(("DASHING", target, f"Dashing to {target}"))
                        elif action_name == "sneak":
                            target = params[3] # ตำแหน่งเป้าหมายคือคำที่ 4
                            parsed_plan.append(("SNEAKING", target, f"Sneaking to {target}"))
                        elif action_name == "steal-treasure":
                            parsed_plan.append(("STEALING", 'vault', "Stealing Diamond!"))
                        elif action_name == "rest":
                            parsed_plan.append(("RESTING", 'vault', "Resting..."))
                        elif action_name == "escape-building":
                            parsed_plan.append(("ESCAPED", 'backdoor', "Escaped successfully!"))
            return parsed_plan
        except FileNotFoundError:
            print(f"หาไฟล์ {filename} ไม่เจอ! โปรดตรวจสอบชื่อไฟล์")
            return [("IDLE", 'backdoor', "No plan found!")]

    def load_step(self):
        if self.step < len(self.plan):
            self.state = self.plan[self.step][0]
            self.target_name = self.plan[self.step][1]
            self.target_pos = LOCATIONS[self.target_name].copy()
            self.message = self.plan[self.step][2]
        else:
            self.state = "ESCAPED"

    def update(self, boids):
        if self.state in ["DASHING", "SNEAKING"]:
            dir_vec = self.target_pos - self.pos
            dist = np.linalg.norm(dir_vec)
            
            speed = 3.5 if self.state == "DASHING" else 1.5
            
            if dist > 5.0:
                # 1. แรงดึงดูดหลัก: มุ่งหน้าไปหาเป้าหมาย
                desired_vel = (dir_vec / dist) * speed
                
                # 2. เพิ่มความซับซ้อน (Wander): ทำให้การเดินมีส่ายซ้ายขวาเล็กน้อยดูเป็นธรรมชาติ
                time_sec = pygame.time.get_ticks() / 1000.0
                wander_x = math.sin(time_sec * 6.0) * 1.5
                wander_y = math.cos(time_sec * 4.0) * 1.5
                desired_vel += np.array([wander_x, wander_y])
                
                # 3. การหลบหลีก (Avoidance): ถ้าวิ่งผ่านฝูงชน ให้พยายามเบี่ยงตัวหลบด้วย
                avoidance = np.array([0.0, 0.0])
                if self.state == "DASHING":
                    for boid in boids:
                        d = np.linalg.norm(self.pos - boid.pos)
                        if 0 < d < 45.0:
                            avoidance += (self.pos - boid.pos) / (d * 0.5) 
                
                desired_vel += avoidance
                
                final_speed = np.linalg.norm(desired_vel)
                if final_speed > speed:
                    desired_vel = (desired_vel / final_speed) * speed
                    
                self.vel = desired_vel
                self.pos += self.vel
                
                if self.state == "DASHING":
                    for boid in boids:
                        d = np.linalg.norm(self.pos - boid.pos)
                        if 0 < d < 40.0:
                            boid.pos += (boid.pos - self.pos) / d * 1.5
            else:
                self.step += 1
                self.load_step()

        elif self.state in ["STEALING", "RESTING"]:
            self.timer += 1
            if self.timer > 60:
                if self.state == "STEALING":
                    self.has_diamond = True
                self.timer = 0
                self.step += 1
                self.load_step()

# ==========================================
# 4. MAIN LOOP
# ==========================================
def main():
    boids = [Boid() for _ in range(50)] # ฝูงชน 50 คนใน Lobby
    lupin = Lupin()
    running = True

    while running:
        screen.fill((30, 30, 40))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # วาดสถานที่
        pygame.draw.rect(screen, (50, 150, 50), (350, 480, 100, 40)) # Backdoor
        pygame.draw.rect(screen, (150, 150, 50), (200, 200, 400, 200), 2) # Lobby Area
        pygame.draw.rect(screen, (150, 50, 50), (350, 80, 100, 40)) # Vault
        
        # วาดเพชร
        if not lupin.has_diamond:
            pygame.draw.circle(screen, (0, 255, 255), (400, 100), 8)

        # อัปเดตและวาด Boids
        for boid in boids:
            boid.flock(boids, lupin)
            boid.update()
            pygame.draw.circle(screen, (200, 200, 200), boid.pos.astype(int), 4)

        # อัปเดตและวาดลูแปง
        lupin.update(boids)
        color = (255, 100, 100) if lupin.state == "DASHING" else (100, 100, 255)
        pygame.draw.circle(screen, color, lupin.pos.astype(int), 10)
        if lupin.has_diamond:
             pygame.draw.circle(screen, (0, 255, 255), (int(lupin.pos[0]+5), int(lupin.pos[1]-5)), 4)

        # วาด UI Text
        info = font.render(f"PDDL Action: {lupin.state}", True, (255, 255, 255))
        msg = font.render(f"Status: {lupin.message}", True, (255, 255, 0))
        screen.blit(info, (10, 10))
        screen.blit(msg, (10, 30))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()