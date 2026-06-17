import pygame
import numpy as np
import random
import math

# ==========================================
# 1. การตั้งค่าหน้าจอและฟิสิกส์
# ==========================================
WIDTH, HEIGHT = 1000, 700
FPS = 60
DT = 1.0 / FPS

# ==========================================
# 2. คลาสจำลองอนุภาค (State Vector)
# ==========================================
class Particle:
    def __init__(self, x, y, radius, mass, is_stochastic=False):
        self.pos = np.array([x, y], dtype=float)
        self.vel = np.array([random.uniform(-150, 150), random.uniform(-150, 150)], dtype=float)
        self.mass = mass
        self.radius = radius
        self.force = np.array([0.0, 0.0], dtype=float)
        
        # ตั้งค่าระบบสุ่ม
        self.is_stochastic = is_stochastic
        self.D = 8.0 if is_stochastic else 0.0

    def apply_force(self, f):
        self.force += f

    def update_kinematics(self, dt):
        """Explicit Euler Integration"""
        acc = self.force / self.mass
        self.vel += acc * dt
        self.pos += self.vel * dt
        
        # จำลองแรงเสียดทานอากาศ (Air Drag) เล็กน้อยให้ระบบเสถียร
        self.vel *= 0.99
        self.force = np.array([0.0, 0.0])

    def apply_stochastic_motion(self):
        """สุ่มแรงกระทำสำหรับอนุภาค Stochastic (Brownian Motion)"""
        if self.is_stochastic:
            force_magnitude = self.D * 800  # แรงสุ่มมหาศาล
            theta = random.uniform(0, 2 * math.pi)
            random_force = np.array([math.cos(theta), math.sin(theta)]) * force_magnitude
            self.apply_force(random_force)

    def check_wall_collision(self):
        """ชนขอบจอแบบสูญเสียพลังงานเล็กน้อย"""
        restitution = 0.9  # เด้งแล้วความเร็วลดลง 10%
        if self.pos[0] - self.radius < 0:
            self.pos[0] = self.radius
            self.vel[0] *= -restitution
        elif self.pos[0] + self.radius > WIDTH:
            self.pos[0] = WIDTH - self.radius
            self.vel[0] *= -restitution

        if self.pos[1] - self.radius < 0:
            self.pos[1] = self.radius
            self.vel[1] *= -restitution
        elif self.pos[1] + self.radius > HEIGHT:
            self.pos[1] = HEIGHT - self.radius
            self.vel[1] *= -restitution

    def get_color(self):
        """คำนวณสีตามความเร็ว (Speed-based coloring)"""
        speed = np.linalg.norm(self.vel)
        if self.is_stochastic:
            # อนุภาคสุ่มจะเป็นสีชมพู/ม่วงสว่าง
            intensity = min(255, int(speed * 0.5) + 100)
            return (intensity, 50, 255)
        else:
            # อนุภาคปกติ: ช้า=ฟ้า, ปานกลาง=เขียว, เร็ว=เหลือง/แดง
            r = min(255, int(speed * 0.4))
            g = min(255, max(100, 255 - int(speed * 0.2)))
            b = max(50, 255 - int(speed * 0.5))
            return (r, g, b)

# ==========================================
# 3. ฟังก์ชันจัดการการชนกันของลูกบอล
# ==========================================
def resolve_collision(p1, p2):
    dist_vec = p1.pos - p2.pos
    dist = np.linalg.norm(dist_vec)
    min_dist = p1.radius + p2.radius

    if dist < min_dist and dist != 0:
        # Positional Correction
        overlap = min_dist - dist
        correction = (dist_vec / dist) * (overlap / 2)
        p1.pos += correction
        p2.pos -= correction

        # Elastic Collision
        normal = dist_vec / dist
        rel_vel = p1.vel - p2.vel
        speed_along_normal = np.dot(rel_vel, normal)

        if speed_along_normal > 0:
            return

        restitution = 0.95
        impulse = -(1 + restitution) * speed_along_normal
        impulse /= (1 / p1.mass) + (1 / p2.mass)

        impulse_vec = impulse * normal
        p1.vel += impulse_vec / p1.mass
        p2.vel -= impulse_vec / p2.mass

# ==========================================
# 4. Main Loop
# ==========================================
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Spectacular Stochastic Dynamics")
    clock = pygame.time.Clock()

    # สร้าง Surface สีดำแบบโปร่งใส สำหรับทำเอฟเฟกต์ Motion Blur (Trail)
    fade_surface = pygame.Surface((WIDTH, HEIGHT))
    fade_surface.fill((10, 10, 15))
    fade_surface.set_alpha(40) # ปรับค่าน้อยลง = หางยาวขึ้น (0-255)

    particles = []
    
    # อนุภาคฟิสิกส์ปกติ (Deterministic) 40 ลูก
    for _ in range(40):
        r = random.uniform(8, 25)
        particles.append(Particle(random.randint(50, WIDTH-50), random.randint(50, HEIGHT-50), r, r**2, is_stochastic=False))

    # อนุภาคเชิงสุ่ม (Stochastic) 15 ลูก
    for _ in range(15):
        r = random.uniform(5, 12)
        particles.append(Particle(random.randint(50, WIDTH-50), random.randint(50, HEIGHT-50), r, r**2, is_stochastic=True))

    running = True
    while running:
        # แทนที่จะล้างจอด้วย screen.fill เราทาทับด้วยสีดำโปร่งใสเพื่อสร้างหางแสง
        screen.blit(fade_surface, (0, 0))
        
        mouse_pos = np.array(pygame.mouse.get_pos(), dtype=float)
        mouse_pressed = pygame.mouse.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # อัปเดตฟิสิกส์
        for p in particles:
            # แรงโน้มถ่วงอ่อนๆ
            p.apply_force(np.array([0.0, 80.0]) * p.mass) 

            # Interactive Force: กดคลิกซ้ายเพื่อสร้างแรงระเบิด (Repulsor) ผลักลูกบอล
            if mouse_pressed[0]:
                dist_vec = p.pos - mouse_pos
                dist = np.linalg.norm(dist_vec)
                if 0 < dist < 300: # ระยะทำการของเมาส์
                    repulsion = (dist_vec / dist) * (150000.0 / dist) # กฎแรงผกผันกับระยะทาง
                    p.apply_force(repulsion * p.mass)

            p.apply_stochastic_motion()
            p.update_kinematics(DT)
            p.check_wall_collision()

        # ตรวจสอบการชนกัน (ระวังอย่าให้จำนวนอนุภาคเยอะไป ไม่งั้นจะแลคจาก n^2)
        for i in range(len(particles)):
            for j in range(i + 1, len(particles)):
                resolve_collision(particles[i], particles[j])

        # วาดอนุภาค
        for p in particles:
            color = p.get_color()
            # วาดลูกบอลหลัก
            pygame.draw.circle(screen, color, (int(p.pos[0]), int(p.pos[1])), int(p.radius))
            # วาดจุดสว่างตรงกลาง (Core) เพื่อให้ดูเรืองแสง
            pygame.draw.circle(screen, (255, 255, 255), (int(p.pos[0]), int(p.pos[1])), int(p.radius * 0.4))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()