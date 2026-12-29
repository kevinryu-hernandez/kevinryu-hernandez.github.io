import asyncio
import pygame
import math

WIDTH, HEIGHT = 900, 600
FPS = 60

WHITE = (255, 255, 255)
BG_COLOR = (248, 250, 252)
PATH_COLOR = (226, 232, 240)
TOWER_COLOR = (37, 99, 235)
TOWER_RANGE = (191, 219, 254)
ENEMY_COLOR = (220, 38, 38)
BULLET_COLOR = (234, 179, 8)
TEXT_COLOR = (15, 32, 42)
BTN_COLOR = (16, 185, 129)

WAYPOINTS = [
    (-30, 150), (220, 150), (220, 450), (520, 450),
    (520, 200), (760, 200), (760, 480), (930, 480)
]

class Enemy:
    def __init__(self, wave):
        self.x, self.y = WAYPOINTS[0]
        self.wp_index = 1
        self.speed = 1.6 + (wave * 0.15)
        self.max_hp = 40 + (wave * 20)
        self.hp = self.max_hp
        self.radius = 16

    def move(self):
        if self.wp_index >= len(WAYPOINTS):
            return True
        tx, ty = WAYPOINTS[self.wp_index]
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        if dist < self.speed:
            self.x, self.y = tx, ty
            self.wp_index += 1
        else:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
        return False

    def draw(self, surface):
        pygame.draw.circle(surface, ENEMY_COLOR, (int(self.x), int(self.y)), self.radius)
        bar_w = 32
        hp_ratio = max(0, self.hp / self.max_hp)
        pygame.draw.rect(surface, (203, 213, 225), (self.x - bar_w // 2, self.y - 26, bar_w, 5))
        pygame.draw.rect(surface, (34, 197, 94), (self.x - bar_w // 2, self.y - 26, int(bar_w * hp_ratio), 5))

class Tower:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.range = 155
        self.cooldown = 0
        self.fire_rate = 32
        self.damage = 18

    def update(self, enemies, bullets):
        if self.cooldown > 0:
            self.cooldown -= 1
            return
        target = None
        min_dist = self.range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_dist:
                min_dist = d
                target = e
            if target:
                bullets.append(Bullet(self.x, self.y, target, self.damage))
                self.cooldown = self.fire_rate

    def draw(self, surface):
        pygame.draw.circle(surface, TOWER_RANGE, (self.x, self.y), self.range, 1)
        pygame.draw.rect(surface, TOWER_COLOR, (self.x - 18, self.y - 18, 36, 36), border_radius=8)
        pygame.draw.circle(surface, WHITE, (self.x, self.y), 8)

class Bullet:
    def __init__(self, x, y, target, damage):
        self.x, self.y = x, y
        self.target = target
        self.damage = damage
        self.speed = 9

    def move(self):
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        dist = math.hypot(dx, dy)
        if dist < self.speed: