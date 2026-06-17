import pygame
import numpy as np
import random
import math

WIDTH, HEIGHT = 800, 600
NUM_BOIDS = 300 
MAX_SPEED = 4.0
MAX_FORCE = 0.1

VISION_RADIUS = 50.0
SEPARATION_RADIUS = 25.0

# ==========================================
# คลาสผู้ล่า (Predator)
# ==========================================
class Predator:
    def __init__(self, x, y):
        self.position = np.array([float(x), float(y)])
        self.velocity = np.array([random.uniform(-1, 1), random.uniform(-1, 1)])
        
        self.max_speed = MAX_SPEED * 1.25 
        self.velocity = (self.velocity / np.linalg.norm(self.velocity)) * self.max_speed
        self.acceleration = np.array([0.0, 0.0])
        self.color = (255, 50, 50)

    def apply_force(self, force):
        self.acceleration += force

    def steer_towards(self, desired_velocity):
        steer = desired_velocity - self.velocity
        norm = np.linalg.norm(steer)
        if norm > MAX_FORCE * 1.5:
            steer = (steer / norm) * (MAX_FORCE * 1.5)
        return steer

    def edges(self):
        self.position[0] %= WIDTH
        self.position[1] %= HEIGHT

    def hunt(self, boids):
        if len(boids) == 0:
            return np.array([0.0, 0.0])

        closest_boid_idx = -1
        min_dist = float('inf')
        
        for i, boid in enumerate(boids):
            dist = np.linalg.norm(self.position - boid.position)
            if dist < min_dist:
                min_dist = dist
                closest_boid_idx = i
        
        if closest_boid_idx != -1:
            target_boid = boids[closest_boid_idx]
            seek_dir = target_boid.position - self.position
            
            if np.linalg.norm(seek_dir) > 0:
                seek_desired = (seek_dir / np.linalg.norm(seek_dir)) * self.max_speed
                return self.steer_towards(seek_desired) * 2.5
                
        return np.array([0.0, 0.0])

    def update(self):
        self.velocity += self.acceleration
        speed = np.linalg.norm(self.velocity)
        if speed > self.max_speed:
            self.velocity = (self.velocity / speed) * self.max_speed
            
        self.position += self.velocity
        self.acceleration *= 0


# ==========================================
# คลาสเหยื่อ (Boid ปกติ)
# ==========================================
class Boid:
    def __init__(self, x, y):
        self.position = np.array([float(x), float(y)])
        self.velocity = np.array([random.uniform(-1, 1), random.uniform(-1, 1)])
        self.velocity = (self.velocity / np.linalg.norm(self.velocity)) * MAX_SPEED
        self.acceleration = np.array([0.0, 0.0])
        
        self.hunger = random.uniform(0, 50)
        self.state = "NORMAL"
        self.color = (150, 200, 255)
        self.panic_timer = 0

    def apply_force(self, force):
        self.acceleration += force

    def steer_towards(self, desired_velocity):
        steer = desired_velocity - self.velocity
        norm = np.linalg.norm(steer)
        if norm > MAX_FORCE:
            steer = (steer / norm) * MAX_FORCE
        return steer

    def edges(self):
        self.position[0] %= WIDTH
        self.position[1] %= HEIGHT

    def update(self):
        self.velocity += self.acceleration
        
        speed = np.linalg.norm(self.velocity)
        current_max_speed = MAX_SPEED * 1.5 if self.state == "PANIC" else MAX_SPEED
        
        if speed > current_max_speed:
            self.velocity = (self.velocity / speed) * current_max_speed
            
        self.position += self.velocity
        self.acceleration *= 0

    def separation(self, neighbors):
        steer = np.array([0.0, 0.0])
        count = 0
        for other, dist in neighbors:
            if 0 < dist < SEPARATION_RADIUS:
                diff = self.position - other.position
                diff /= (dist * dist)
                steer += diff
                count += 1
        if count > 0:
            steer /= count
            if np.linalg.norm(steer) > 0:
                steer = (steer / np.linalg.norm(steer)) * MAX_SPEED
                return self.steer_towards(steer)
        return np.array([0.0, 0.0])

    def alignment(self, neighbors):
        sum_vel = np.array([0.0, 0.0])
        count = 0
        for other, dist in neighbors:
            sum_vel += other.velocity
            count += 1
        if count > 0:
            sum_vel /= count
            if np.linalg.norm(sum_vel) > 0:
                sum_vel = (sum_vel / np.linalg.norm(sum_vel)) * MAX_SPEED
                return self.steer_towards(sum_vel)
        return np.array([0.0, 0.0])

    def cohesion(self, neighbors):
        center_of_mass = np.array([0.0, 0.0])
        count = 0
        for other, dist in neighbors:
            center_of_mass += other.position
            count += 1
        if count > 0:
            center_of_mass /= count
            desired = center_of_mass - self.position
            if np.linalg.norm(desired) > 0:
                desired = (desired / np.linalg.norm(desired)) * MAX_SPEED
                return self.steer_towards(desired)
        return np.array([0.0, 0.0])

    def cognitive_behavior(self, env, neighbors):
        force = np.array([0.0, 0.0])
        foods = env['foods']
        predators = env['predators']
        
        if self.panic_timer > 0:
            self.panic_timer -= 1
        
        # 1. Alarm Propagation & Predator Evasion 
        closest_predator = None
        min_pred_dist = float('inf')
        
        # ค้นหาว่ามีผู้ล่าตัวไหนอยู่ใกล้ตัวบ้าง
        for pred in predators:
            dist_to_pred = np.linalg.norm(self.position - pred.position)
            if dist_to_pred < 150.0:
                self.panic_timer = 60 # เห็นผู้ล่า
                if dist_to_pred < min_pred_dist:
                    min_pred_dist = dist_to_pred
                    closest_predator = pred
        
        # กลัวจากเพื่อน
        if self.panic_timer == 0:
            for other, dist in neighbors:
                if other.panic_timer > 30:
                    self.panic_timer = 30 
                    break

        if self.panic_timer > 0:
            self.state = "PANIC"
            self.color = (255, 100, 100)
            self.hunger += 0.1
            
            if closest_predator is not None:
                flee_dir = self.position - closest_predator.position
                if np.linalg.norm(flee_dir) > 0:
                    flee_desired = (flee_dir / np.linalg.norm(flee_dir)) * (MAX_SPEED * 1.5)
                    force += self.steer_towards(flee_desired) * 3.0
            
            return force

        # 2. Resource Foraging (การหาอาหารตามค่าความหิว)
        self.state = "NORMAL"
        self.color = (150, 200, 255) 
        self.hunger += 0.02

        if self.hunger > 60:
            self.state = "HUNGRY"
            self.color = (50, 255, 50) 
            
            closest_food_idx = -1
            min_dist = float('inf')
            
            for i, food in enumerate(foods):
                dist = np.linalg.norm(self.position - food)
                if dist < min_dist:
                    min_dist = dist
                    closest_food_idx = i
            
            if closest_food_idx != -1:
                if min_dist < 10.0:
                    foods.pop(closest_food_idx) 
                    self.hunger = 0 
                else:
                    target_food = foods[closest_food_idx]
                    seek_dir = target_food - self.position
                    if np.linalg.norm(seek_dir) > 0:
                        seek_desired = (seek_dir / np.linalg.norm(seek_dir)) * MAX_SPEED
                        force += self.steer_towards(seek_desired) * 2.0
        
        return force


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Cognitive Boids: Left Click = Food, Right Click = Spawn Predator")
    clock = pygame.time.Clock()

    boids = [Boid(random.uniform(0, WIDTH), random.uniform(0, HEIGHT)) for _ in range(NUM_BOIDS)]
    foods = [np.array([random.uniform(100, WIDTH-100), random.uniform(100, HEIGHT-100)]) for _ in range(5)]
    predators = []

    running = True
    while running:
        screen.fill((30, 30, 30))

        env = {
            'predators': predators,
            'foods': foods
        }

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # คลิกซ้าย = เสกอาหาร
                    foods.append(np.array(pygame.mouse.get_pos(), dtype=float))
                elif event.button == 3: # คลิกขวา = เสกนักล่า
                    predators.append(Predator(pygame.mouse.get_pos()[0], pygame.mouse.get_pos()[1]))

        # ==========================================
        # 1. จัดการฝูงนกปกติ (Boids) พร้อมระบบ Grid
        # ==========================================
        CELL_SIZE = VISION_RADIUS
        grid = {}
        
        for boid in boids:
            cell_x = int(boid.position[0] // CELL_SIZE)
            cell_y = int(boid.position[1] // CELL_SIZE)
            cell_key = (cell_x, cell_y)
            if cell_key not in grid: grid[cell_key] = []
            grid[cell_key].append(boid)

        VISION_RADIUS_SQ = VISION_RADIUS ** 2

        for boid in boids:
            neighbors = []
            cell_x = int(boid.position[0] // CELL_SIZE)
            cell_y = int(boid.position[1] // CELL_SIZE)

            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    adj_cell = (cell_x + dx, cell_y + dy)
                    if adj_cell in grid:
                        for other in grid[adj_cell]:
                            if boid is not other:
                                diff_x = boid.position[0] - other.position[0]
                                diff_y = boid.position[1] - other.position[1]
                                dist_sq = diff_x*diff_x + diff_y*diff_y
                                if dist_sq < VISION_RADIUS_SQ:
                                    dist = math.sqrt(dist_sq) 
                                    neighbors.append((other, dist))

            boid.edges()
            sep = boid.separation(neighbors)
            ali = boid.alignment(neighbors)
            coh = boid.cohesion(neighbors)
            cog = boid.cognitive_behavior(env, neighbors)

            flock_weight = 0.2 if boid.state in ["PANIC", "HUNGRY"] else 1.0
            
            boid.apply_force(sep * 1.5)
            boid.apply_force(ali * 1.0 * flock_weight)
            boid.apply_force(coh * 1.0 * flock_weight)
            boid.apply_force(cog * 1.0) 

        # ==========================================
        # 2. จัดการผู้ล่า (Predators)
        # ==========================================
        for pred in predators:
            pred.edges()
            hunt_force = pred.hunt(boids)
            pred.apply_force(hunt_force)
            pred.update()

        # ==========================================
        # 3. วาดผล (Drawing)
        # ==========================================
        # อัปเดตและวาดนก
        for boid in boids:
            boid.update()
            angle = math.atan2(boid.velocity[1], boid.velocity[0])
            p1 = boid.position + np.array([math.cos(angle), math.sin(angle)]) * 6
            p2 = boid.position + np.array([math.cos(angle + 2.5), math.sin(angle + 2.5)]) * 5
            p3 = boid.position + np.array([math.cos(angle - 2.5), math.sin(angle - 2.5)]) * 5
            pygame.draw.polygon(screen, boid.color, [p1, p2, p3])

        # วาดอาหาร (สีเหลือง)
        for food in foods:
            pygame.draw.circle(screen, (255, 255, 0), food.astype(int), 4)

        # วาดผู้ล่า (สามเหลี่ยมสีแดงขนาดใหญ่ และมีวงแหวนเรดาร์ 150 หน่วย)
        for pred in predators:
            pygame.draw.circle(screen, (255, 50, 50), pred.position.astype(int), 150, 1) # เรดาร์น่ากลัว
            angle = math.atan2(pred.velocity[1], pred.velocity[0])
            p1 = pred.position + np.array([math.cos(angle), math.sin(angle)]) * 12
            p2 = pred.position + np.array([math.cos(angle + 2.5), math.sin(angle + 2.5)]) * 10
            p3 = pred.position + np.array([math.cos(angle - 2.5), math.sin(angle - 2.5)]) * 10
            pygame.draw.polygon(screen, pred.color, [p1, p2, p3])

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()