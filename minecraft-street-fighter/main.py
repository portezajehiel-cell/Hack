#!/usr/bin/env python3
"""
MINECRAFT STREET FIGHTER
A 2D Street-Fighter-style fighting game with a Minecraft theme.
Built with pygame. Works on desktop (keyboard) and mobile (multi-touch
on-screen controls -- run with Pydroid 3 / Termux on Android).

Run:        python main.py
Auto-test:  python main.py --autotest   (CPU vs CPU, headless)
"""
import os
import sys
import math
import random

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------
VW, VH = 1280, 720
GROUND_Y = 600
GRAVITY = 0.9
JUMP_VY = -17.5
WALL_L, WALL_R = 60, VW - 60
ROUND_TIME = 60
ROUNDS_TO_WIN = 2
FPS = 60

STATE_TITLE = "title"
STATE_SELECT = "select"
STATE_FIGHT = "fight"

# ----------------------------------------------------------------------------
# Character definitions
# ----------------------------------------------------------------------------
CHAR_DEFS = {
    "steve": dict(
        name="STEVE", title="THE MINER",
        skin=(176, 127, 92), hair=(59, 39, 26), shirt=(0, 148, 199),
        pants=(66, 84, 190), shoes=(69, 69, 69), eyes=(255, 255, 255),
        pupils=(76, 60, 152), speed=4.4, power=1.0, arms=True,
        special_kind="melee", special_color=(93, 219, 213),
        special=dict(startup=11, active=8, recovery=20, dmg=15, reach=165,
                     knock=11, hitstun=30, lift=-6),
    ),
    "alex": dict(
        name="ALEX", title="THE SCOUT",
        skin=(240, 190, 154), hair=(199, 106, 33), shirt=(91, 172, 71),
        pants=(109, 74, 46), shoes=(139, 99, 61), eyes=(255, 255, 255),
        pupils=(69, 105, 63), speed=5.1, power=0.85, arms=True,
        special_kind="melee", special_color=(23, 217, 111),
        special=dict(startup=10, active=8, recovery=18, dmg=13, reach=150,
                     knock=9, hitstun=26, lift=-13),
    ),
    "creeper": dict(
        name="CREEPER", title="THAT'S A NICE FACE",
        skin=(77, 176, 65), hair=(70, 160, 60), shirt=(88, 190, 76),
        pants=(66, 152, 56), shoes=(60, 140, 52), eyes=(0, 0, 0),
        pupils=(0, 0, 0), speed=3.8, power=1.2, arms=False,
        special_kind="projectile", special_color=(255, 220, 80),
        special=dict(startup=22, active=4, recovery=26, dmg=16, reach=0,
                     knock=14, hitstun=32, lift=-10),
    ),
    "zombie": dict(
        name="ZOMBIE", title="THE UNDEAD",
        skin=(70, 140, 90), hair=(60, 120, 78), shirt=(0, 170, 187),
        pants=(52, 74, 160), shoes=(50, 50, 50), eyes=(0, 0, 0),
        pupils=(0, 0, 0), speed=3.6, power=1.15, arms=True,
        special_kind="flurry", special_color=(140, 200, 100),
        special=dict(startup=8, active=26, recovery=20, dmg=5, reach=110,
                     knock=5, hitstun=14, lift=-3, hits=3),
    ),
    "skeleton": dict(
        name="SKELETON", title="THE ARCHER",
        skin=(203, 203, 203), hair=(180, 180, 180), shirt=(170, 170, 170),
        pants=(150, 150, 150), shoes=(130, 130, 130), eyes=(0, 0, 0),
        pupils=(0, 0, 0), speed=4.9, power=0.8, arms=True,
        special_kind="projectile", special_color=(229, 229, 229),
        special=dict(startup=16, active=4, recovery=20, dmg=11, reach=0,
                     knock=7, hitstun=22, lift=0),
    ),
    "enderman": dict(
        name="ENDERMAN", title="DON'T STARE",
        skin=(16, 16, 20), hair=(10, 10, 14), shirt=(20, 18, 26),
        pants=(12, 12, 16), shoes=(8, 8, 10), eyes=(222, 121, 252),
        pupils=(170, 60, 220), speed=5.0, power=1.05, arms=True,
        special_kind="teleport", special_color=(190, 80, 255),
        special=dict(startup=14, active=8, recovery=22, dmg=14, reach=140,
                     knock=10, hitstun=28, lift=-8),
    ),
}
CHAR_ORDER = ["steve", "alex", "creeper", "zombie", "skeleton", "enderman"]

ATTACKS = {
    "punch": dict(startup=5, active=4, recovery=9, dmg=5, reach=92,
                  knock=4, hitstun=14, lift=0),
    "kick": dict(startup=9, active=5, recovery=16, dmg=9, reach=125,
                 knock=8, hitstun=22, lift=-4),
}

# ----------------------------------------------------------------------------
# Touch / input buttons (virtual coordinates)
# ----------------------------------------------------------------------------
BTN_DEFS = {
    "left":    pygame.Rect(36, 540, 132, 132),
    "right":   pygame.Rect(184, 540, 132, 132),
    "jump":    pygame.Rect(110, 402, 132, 132),
    "punch":   pygame.Rect(852, 570, 130, 122),
    "kick":    pygame.Rect(1000, 486, 130, 122),
    "special": pygame.Rect(1146, 570, 110, 122),
    "block":   pygame.Rect(1146, 402, 110, 122),
}
BTN_COLORS = {
    "left": (60, 60, 66), "right": (60, 60, 66), "jump": (60, 130, 60),
    "punch": (170, 60, 60), "kick": (190, 120, 50),
    "special": (80, 90, 200), "block": (110, 110, 120),
}
BTN_LABELS = {"left": "<", "right": ">", "jump": "JUMP", "punch": "PUNCH",
              "kick": "KICK", "special": "SPCL", "block": "BLOCK"}

# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
_FONT_CACHE = {}


def font(size):
    f = _FONT_CACHE.get(size)
    if f is None:
        try:
            f = pygame.font.SysFont("couriernew", size, bold=True)
        except Exception:
            f = pygame.font.Font(None, size)
        _FONT_CACHE[size] = f
    return f


def draw_text(surf, text, fnt, color, center=None, topleft=None,
              topright=None, shadow=2):
    img = fnt.render(text, True, color)
    pos = img.get_rect()
    if center:
        pos.center = center
    elif topright:
        pos.topright = topright
    else:
        pos.topleft = topleft
    if shadow:
        sh = fnt.render(text, True, (20, 20, 20))
        surf.blit(sh, (pos.x + shadow, pos.y + shadow))
    surf.blit(img, pos)
    return pos


def darker(color, f=0.65):
    return (int(color[0] * f), int(color[1] * f), int(color[2] * f))


def lighter(color, f=1.25):
    return (min(255, int(color[0] * f)), min(255, int(color[1] * f)),
            min(255, int(color[2] * f)))


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v

# ----------------------------------------------------------------------------
# Stages
# ----------------------------------------------------------------------------
STAGES = {
    "overworld": dict(sky_top=(104, 168, 232), sky_bot=(176, 214, 245),
                      sun=(255, 236, 120), hill=(96, 170, 80),
                      grass=(116, 190, 88), dirt=(134, 96, 67),
                      stone=(125, 125, 125), cloud=(240, 244, 250)),
    "nether": dict(sky_top=(60, 8, 8), sky_bot=(120, 20, 16),
                   sun=(255, 120, 40), hill=(110, 40, 36),
                   grass=(150, 60, 50), dirt=(90, 30, 26),
                   stone=(70, 24, 22), cloud=(140, 40, 30)),
    "the_end": dict(sky_top=(8, 6, 16), sky_bot=(22, 14, 38),
                    sun=(230, 230, 180), hill=(220, 224, 130),
                    grass=(221, 223, 140), dirt=(56, 52, 88),
                    stone=(40, 36, 66), cloud=(90, 70, 130)),
}


def build_stage(name):
    p = STAGES[name]
    surf = pygame.Surface((VW, VH))
    for y in range(VH):
        t = y / VH
        c = (int(p["sky_top"][0] + (p["sky_bot"][0] - p["sky_top"][0]) * t),
             int(p["sky_top"][1] + (p["sky_bot"][1] - p["sky_top"][1]) * t),
             int(p["sky_top"][2] + (p["sky_bot"][2] - p["sky_top"][2]) * t))
        pygame.draw.rect(surf, c, (0, y, VW, 1))
    rng = random.Random(abs(hash(name)) & 0xFFFF)
    pygame.draw.rect(surf, p["sun"], (1020, 70, 90, 90))
    pygame.draw.rect(surf, lighter(p["sun"], 1.3), (1040, 90, 50, 50))
    for _ in range(7):
        cx, cy = rng.randint(0, VW - 200), rng.randint(50, 260)
        for _ in range(rng.randint(3, 6)):
            w, h = rng.randint(30, 90), rng.randint(18, 30)
            pygame.draw.rect(surf, p["cloud"], (cx, cy, w, h))
            cx += rng.randint(20, 60)
            cy += rng.randint(-8, 8)
    for hx in range(-40, VW + 80, 64):
        hgt = rng.randint(60, 190)
        for ly in range(hgt):
            pygame.draw.rect(surf, p["hill"], (hx, GROUND_Y - 96 - ly, 64, 1))
        pygame.draw.rect(surf, darker(p["hill"], 0.85),
                         (hx, GROUND_Y - 96, 64, 8))
    block = 40
    for gx in range(0, VW, block):
        pygame.draw.rect(surf, p["grass"], (gx, GROUND_Y, block, block))
        pygame.draw.rect(surf, darker(p["grass"], 0.8), (gx, GROUND_Y, block, 6))
    for gy in range(GROUND_Y + block, VH, block):
        for gx in range(0, VW, block):
            base = p["dirt"] if gy < GROUND_Y + block * 3 else p["stone"]
            pygame.draw.rect(surf, base, (gx, gy, block, block))
            if rng.random() < 0.35:
                sc = darker(base, 0.85)
                pygame.draw.rect(surf, sc,
                                 (gx + rng.randint(4, 22), gy + rng.randint(6, 24),
                                  rng.randint(5, 12), rng.randint(4, 9)))
    return surf

# ----------------------------------------------------------------------------
# Particles & projectiles
# ----------------------------------------------------------------------------
class Particle:
    def __init__(self, x, y, color, vx=0, vy=0, life=30, size=7, grav=0.35):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.life = life
        self.max_life = life
        self.size = size
        self.grav = grav
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.grav
        self.life -= 1

    def draw(self, surf):
        if self.life <= 0:
            return
        a = self.life / self.max_life
        s = max(2, int(self.size * a))
        pygame.draw.rect(surf, self.color,
                         (int(self.x) - s // 2, int(self.y) - s // 2, s, s))


class Projectile:
    def __init__(self, owner, x, y, vx, dmg, knock, hitstun, lift, kind):
        self.owner = owner
        self.x, self.y = x, y
        self.vx = vx
        self.dmg = dmg
        self.knock = knock
        self.hitstun = hitstun
        self.lift = lift
        self.kind = kind
        self.dead = False
        self.life = 130

    def update(self):
        self.x += self.vx
        self.life -= 1
        if self.life <= 0 or self.x < -60 or self.x > VW + 60:
            self.dead = True

    def rect(self):
        if self.kind == "arrow":
            return pygame.Rect(self.x - 26, self.y - 4, 52, 8)
        return pygame.Rect(self.x - 24, self.y - 24, 48, 48)

    def draw(self, surf):
        r = self.rect()
        if self.kind == "arrow":
            pygame.draw.rect(surf, (229, 229, 229), r)
            pygame.draw.rect(surf, (229, 200, 160), (r.right - 8, r.y - 2, 8, 12))
            pygame.draw.rect(surf, (240, 240, 240), (r.x, r.y - 4, 6, 16))
        else:
            fl = (255, 255, 255) if pygame.time.get_ticks() // 80 % 2 else \
                (255, 200, 60)
            pygame.draw.rect(surf, fl, r)
            pygame.draw.rect(surf, (255, 120, 20),
                             (r.x + 6, r.y + 6, r.w - 12, r.h - 12))
            pygame.draw.rect(surf, (255, 255, 200),
                             (r.centerx - 4, r.centery - 4, 8, 8))

# ----------------------------------------------------------------------------
# Fighter
# ----------------------------------------------------------------------------
class Fighter:
    W, H = 76, 150

    def __init__(self, kind, x, facing, name_tag="P1"):
        self.kind = kind
        self.defn = CHAR_DEFS[kind]
        self.x = x
        self.y = GROUND_Y
        self.vx = 0.0
        self.vy = 0.0
        self.facing = facing
        self.hp = 100
        self.meter = 0
        self.rounds = 0
        self.name_tag = name_tag
        self.state = "idle"          # idle walk jump block attack hurt ko
        self.attack = None
        self.phase = 0
        self.hit_done = False
        self.flurry_hits = 0
        self.hurt_timer = 0
        self.anim = 0
        self.ai_timer = 0
        self.ai_plan = "idle"
        self.flash = 0
        self.prev_inputs = {}
        self.teleported = False

    def hurtbox(self):
        if self.state == "ko":
            return pygame.Rect(self.x - 60, GROUND_Y - 44, 120, 44)
        h = 96 if self.state == "jump" or self.y < GROUND_Y else 150
        return pygame.Rect(self.x - 30, int(self.y) - h, 60, h)

    def attack_box(self):
        a = self.attack
        if a is None:
            return None
        reach = a["reach"]
        if reach <= 0:
            return None
        height = 70 if a["name"] == "kick" or reach > 130 else 56
        r = pygame.Rect(0, 0, reach, height)
        r.midbottom = (self.x + self.facing * (30 + reach // 2),
                       int(self.y) - 34)
        return r

    def read_inputs(self, keys=None, touch=None, mapping=None):
        inp = {k: False for k in ("left", "right", "jump", "punch",
                                  "kick", "special", "block")}
        if keys is not None and mapping:
            for act, keycode in mapping.items():
                if keys[keycode]:
                    inp[act] = True
        if touch:
            for act in inp:
                if touch.get(act):
                    inp[act] = True
        return inp

    def just(self, inp, act):
        return inp[act] and not self.prev_inputs.get(act)

    def start_attack(self, name):
        spec = ATTACKS[name] if name in ATTACKS else self.defn["special"]
        self.attack = dict(spec)
        self.attack["name"] = name
        self.state = "attack"
        self.phase = 0
        self.hit_done = False
        self.flurry_hits = 0
        self.teleported = False
        if name == "special":
            self.meter = 0
            self.flash = 14

    def take_hit(self, dmg, knock, hitstun, lift, from_dir, attacker):
        blocked = (self.state == "block" and self.facing == -from_dir)
        if blocked:
            dmg = max(1, int(dmg * 0.15))
            knock = max(2, knock // 3)
            hitstun = 8
            lift = 0
            for _ in range(6):
                particles.append(Particle(
                    self.x - from_dir * 30, self.y - 80, (200, 210, 255),
                    random.uniform(-3, 3) - from_dir * 2,
                    random.uniform(-4, 0), 22, 6, 0.2))
        self.hp = max(0, self.hp - int(dmg * attacker.defn["power"]))
        self.meter = min(100, self.meter + 6)
        attacker.meter = min(100, attacker.meter + 9)
        self.state = "hurt" if self.hp > 0 else "ko"
        self.hurt_timer = hitstun if self.hp > 0 else 999
        self.vx = from_dir * knock * 0.9
        if lift:
            self.vy = lift
            self.y -= 1
        col = (150, 170, 255) if blocked else (180, 40, 40)
        for _ in range(4 if blocked else 8):
            particles.append(Particle(
                self.x, self.y - random.randint(40, 110), col,
                random.uniform(-4, 4), random.uniform(-5, 1), 26,
                random.randint(4, 8)))
        if not blocked:
            for _ in range(5):
                particles.append(Particle(
                    self.x, self.y - random.randint(30, 90), (255, 220, 120),
                    random.uniform(-3, 3), random.uniform(-4, 0), 18, 5, 0.25))
        return blocked

    # -- AI -----------------------------------------------------------------
    def ai_inputs(self, foe):
        inp = {k: False for k in ("left", "right", "jump", "punch",
                                  "kick", "special", "block")}
        if self.state == "ko" or foe.state == "ko":
            return inp
        self.ai_timer -= 1
        dist = abs(foe.x - self.x)
        toward = 1 if foe.x > self.x else -1
        if self.ai_timer <= 0:
            self.ai_timer = random.randint(14, 34)
            r = random.random()
            if dist > 330:
                self.ai_plan = "approach" if r < 0.85 else "wait"
            elif dist > 170:
                if self.meter >= 100 and self.defn["special_kind"] == \
                        "projectile" and r < 0.5:
                    self.ai_plan = "special"
                elif r < 0.7:
                    self.ai_plan = "approach"
                elif r < 0.85:
                    self.ai_plan = "jump"
                else:
                    self.ai_plan = "wait"
            else:
                if self.meter >= 100 and r < 0.4:
                    self.ai_plan = "special"
                elif r < 0.55:
                    self.ai_plan = "punch"
                elif r < 0.75:
                    self.ai_plan = "kick"
                elif r < 0.9:
                    self.ai_plan = "block"
                else:
                    self.ai_plan = "retreat"
        plan = self.ai_plan
        if plan == "approach":
            inp["right" if toward > 0 else "left"] = True
        elif plan == "retreat":
            inp["left" if toward > 0 else "right"] = True
        elif plan == "jump":
            inp["jump"] = True
            inp["right" if toward > 0 else "left"] = True
        elif plan in ("punch", "kick", "special", "block"):
            inp[plan] = True
            if plan != "block" and random.random() < 0.6:
                self.ai_plan = "idle"
        return inp

    # -- update -------------------------------------------------------------
    def update(self, inp, foe):
        self.anim += 1
        if self.flash:
            self.flash -= 1

        if self.state == "ko":
            self.vx *= 0.9
            self.x = clamp(self.x + self.vx, WALL_L, WALL_R)
            self.prev_inputs = inp
            return

        if self.state == "hurt":
            self.hurt_timer -= 1
            self.x += self.vx
            self.vx *= 0.86
            if self.y < GROUND_Y or self.vy < 0:
                self.y += self.vy
                self.vy += GRAVITY
                if self.y >= GROUND_Y:
                    self.y = GROUND_Y
                    self.vy = 0
            if self.hurt_timer <= 0:
                self.state = "idle"
            self.face_foe(foe)
            self.x = clamp(self.x, WALL_L, WALL_R)
            self.prev_inputs = inp
            return

        if self.state == "attack":
            self.update_attack(foe)
            self.x = clamp(self.x, WALL_L, WALL_R)
            self.prev_inputs = inp
            return

        spd = self.defn["speed"]
        if self.state == "block":
            self.vx = 0
            if not inp["block"]:
                self.state = "idle"
        else:
            if inp["block"]:
                self.state = "block"
            elif inp["left"] and not inp["right"]:
                self.vx = -spd
                self.state = "walk"
            elif inp["right"] and not inp["left"]:
                self.vx = spd
                self.state = "walk"
            else:
                self.vx *= 0.5
                if abs(self.vx) < 0.4:
                    self.vx = 0
                if self.y >= GROUND_Y and self.state == "walk":
                    self.state = "idle"
            if self.just(inp, "jump") and self.y >= GROUND_Y:
                self.vy = JUMP_VY
                self.y -= 1
                self.state = "jump"
            elif self.just(inp, "punch"):
                self.start_attack("punch")
            elif self.just(inp, "kick"):
                self.start_attack("kick")
            elif self.just(inp, "special") and self.meter >= 100:
                self.start_attack("special")

        if self.y < GROUND_Y or self.vy < 0:
            self.y += self.vy
            self.vy += GRAVITY
            if self.y >= GROUND_Y:
                self.y = GROUND_Y
                self.vy = 0
                if self.state == "jump":
                    self.state = "idle"
        self.x += self.vx
        self.x = clamp(self.x, WALL_L, WALL_R)
        self.face_foe(foe)
        self.prev_inputs = inp

    def face_foe(self, foe):
        if self.state not in ("attack", "hurt", "ko"):
            self.facing = 1 if foe.x >= self.x else -1

    def update_attack(self, foe):
        a = self.attack
        self.phase += 1
        self.vx *= 0.8
        self.x += self.vx

        name = a["name"]
        if name == "special":
            kind = self.defn["special_kind"]
            if kind == "projectile" and self.phase == a["startup"]:
                for _ in range(10):
                    particles.append(Particle(
                        self.x + self.facing * 40, self.y - 80,
                        self.defn["special_color"], random.uniform(-2, 2),
                        random.uniform(-2, 2), 20, 6, 0.05))
                speed = 13 if self.kind == "skeleton" else 9.5
                projectiles.append(Projectile(
                    self, self.x + self.facing * 55, self.y - 84,
                    self.facing * speed, a["dmg"], a["knock"], a["hitstun"],
                    a["lift"], "arrow" if self.kind == "skeleton" else "blast"))
            elif kind == "teleport" and self.phase == a["startup"] // 2 \
                    and not self.teleported:
                self.teleported = True
                tx = foe.x - foe.facing * 90
                for _ in range(12):
                    particles.append(Particle(
                        self.x, self.y - random.randint(20, 130),
                        (170, 80, 255), random.uniform(-3, 3),
                        random.uniform(-3, 3), 30, 7, 0.02))
                self.x = clamp(tx, WALL_L, WALL_R)
                self.facing = 1 if foe.x >= self.x else -1
                for _ in range(12):
                    particles.append(Particle(
                        self.x, self.y - random.randint(20, 130),
                        (170, 80, 255), random.uniform(-3, 3),
                        random.uniform(-3, 3), 30, 7, 0.02))

        total = a["startup"] + a["active"] + a["recovery"]
        if a["startup"] <= self.phase < a["startup"] + a["active"]:
            if name == "special" and self.defn["special_kind"] == "flurry":
                interval = max(1, a["active"] // a.get("hits", 3))
                if (self.phase - a["startup"]) % interval == 0 and \
                        self.flurry_hits < a.get("hits", 3):
                    box = self.attack_box()
                    if box and box.colliderect(foe.hurtbox()) and \
                            foe.state != "ko":
                        self.flurry_hits += 1
                        resolve_hit(self, foe, a)
            elif not self.hit_done:
                box = self.attack_box()
                if box and box.colliderect(foe.hurtbox()) and \
                        foe.state != "ko":
                    self.hit_done = True
                    resolve_hit(self, foe, a)
        if self.phase >= total:
            self.attack = None
            self.state = "idle"
        self.face_foe(foe)

    # -- drawing ------------------------------------------------------------
    def draw(self, surf):
        d = self.defn
        x, y = int(self.x), int(self.y)
        f = self.facing
        hurt = self.state == "hurt"
        block = self.state == "block"
        air = self.y < GROUND_Y

        if self.state == "ko":
            base = y - 46
            pygame.draw.rect(surf, d["shirt"], (x - 66, base, 96, 44))
            pygame.draw.rect(surf, d["pants"], (x + 22, base + 6, 44, 34))
            pygame.draw.rect(surf, d["skin"], (x - 100, base - 4, 46, 46))
            ex = (222, 121, 252) if self.kind == "enderman" else (255, 60, 60)
            pygame.draw.rect(surf, ex, (x - 92, base + 12, 12, 10))
            pygame.draw.rect(surf, ex, (x - 70, base + 12, 12, 10))
            return

        walk = self.state == "walk" and abs(self.vx) > 0.5
        swing = math.sin(self.anim * 0.25) * 10 if walk else 0
        bob = math.sin(self.anim * 0.1) * 2 if self.state == "idle" else 0
        atk = self.attack
        body_y = y - 150 - (6 if air else 0) + (6 if hurt else 0)

        def rect_at(ru, rv, rw, rh, color):
            u = 5
            if f > 0:
                pygame.draw.rect(surf, color,
                                 (int(x + ru * u), int(body_y + rv * u + bob),
                                  int(rw * u), int(rh * u)))
            else:
                pygame.draw.rect(surf, color,
                                 (int(x - ru * u - rw * u),
                                  int(body_y + rv * u + bob),
                                  int(rw * u), int(rh * u)))

        leg_h = 5.4
        kicking = atk and atk["name"] == "kick" and \
            atk["startup"] <= self.phase < atk["startup"] + atk["active"]
        if kicking:
            rect_at(1.6, 19.4, 1.2, leg_h, d["pants"])
            rect_at(2.4, 20.8, 6.4, 1.2, d["pants"])
            rect_at(8.4, 20.8, 0.9, 1.2, d["shoes"])
        else:
            lo = swing * 0.05
            rect_at(2.0 - lo, 19.4, 1.7, leg_h, d["pants"])
            rect_at(2.0 - lo, 19.4 + leg_h, 1.7, 0.7, d["shoes"])
            rect_at(4.2 + lo, 19.4, 1.7, leg_h, d["pants"])
            rect_at(4.2 + lo, 19.4 + leg_h, 1.7, 0.7, d["shoes"])

        torso_col = d["shirt"]
        if self.flash and self.flash % 4 < 2:
            torso_col = (255, 255, 255)
        rect_at(2.0, 14.6, 4.0, 5.0, torso_col)
        if self.kind == "creeper":
            rect_at(3.0, 16.2, 1.2, 2.0, darker(d["shirt"], 0.8))
        if self.kind == "skeleton":
            for i in range(3):
                rect_at(2.2, 15.0 + i * 1.4, 3.6, 0.5, (120, 120, 120))

        if d["arms"]:
            punching = atk and atk["name"] == "punch" and \
                atk["startup"] <= self.phase < atk["startup"] + atk["active"]
            specialing = atk and atk["name"] == "special" and \
                atk["startup"] <= self.phase < atk["startup"] + atk["active"]
            if block:
                rect_at(3.0, 14.8, 1.2, 4.2, d["skin"])
                rect_at(2.4, 14.4, 2.6, 1.0, d["skin"])
            elif punching or specialing:
                rect_at(4.6, 15.4, 4.6, 1.4, d["skin"])
                rect_at(1.2, 15.0, 1.2, 3.6, d["skin"])
            elif kicking:
                rect_at(4.4, 15.0, 1.4, 3.8, d["skin"])
                rect_at(1.2, 16.4, 1.4, 3.2, d["skin"])
            elif hurt:
                rect_at(1.0, 14.2, 1.4, 4.0, d["skin"])
                rect_at(4.6, 14.2, 1.4, 4.0, d["skin"])
            else:
                ao = swing * 0.04
                rect_at(1.2 - ao, 14.8, 1.2, 4.4, d["skin"])
                rect_at(5.6 + ao, 14.8, 1.2, 4.4, d["skin"])

        hx = 2.4
        rect_at(hx, 9.8, 3.2, 3.2, d["skin"])
        rect_at(hx, 9.8, 3.2, 0.7, d["hair"])
        if self.kind in ("steve", "zombie"):
            rect_at(hx, 9.8, 0.6, 1.6, d["hair"])
            rect_at(hx + 2.6, 9.8, 0.6, 1.6, d["hair"])
        if self.kind == "alex":
            rect_at(hx, 9.8, 3.2, 0.9, d["hair"])
            rect_at(hx + 2.4, 10.6, 0.8, 2.0, d["hair"])
        if self.kind == "creeper":
            rect_at(hx + 0.4, 10.6, 0.8, 0.8, (0, 0, 0))
            rect_at(hx + 2.0, 10.6, 0.8, 0.8, (0, 0, 0))
            rect_at(hx + 1.2, 11.6, 0.8, 1.2, (0, 0, 0))
            rect_at(hx + 0.9, 12.4, 0.5, 0.6, (0, 0, 0))
            rect_at(hx + 1.8, 12.4, 0.5, 0.6, (0, 0, 0))
        else:
            ex1 = hx + (1.8 if f > 0 else 0.6)
            ex2 = hx + (0.7 if f > 0 else 1.9)
            rect_at(ex1, 10.9, 0.8, 0.6, d["eyes"])
            rect_at(ex2, 10.9, 0.5, 0.6, d["pupils"])
            if self.kind in ("steve", "alex", "zombie"):
                rect_at(hx + 1.2, 12.3, 0.8, 0.35, darker(d["skin"], 0.7))
            if self.kind == "enderman":
                rect_at(ex1, 10.9, 0.8, 0.6, (222, 121, 252))
                rect_at(ex2, 10.9, 0.5, 0.6, (222, 121, 252))

        if atk and atk["name"] == "special":
            col = d["special_color"]
            ph = self.phase
            su, act = atk["startup"], atk["active"]
            if d["special_kind"] in ("melee", "teleport") and ph >= su:
                prog = min(1.0, (ph - su) / max(1, act))
                ang = -0.9 + prog * 1.9
                ox2 = x + f * 30
                oy2 = body_y + 74 + bob
                for i in range(6):
                    tx = ox2 + f * math.cos(ang - 0.12 * i) * (70 + i * 12)
                    ty = oy2 + math.sin(ang - 0.12 * i) * (70 + i * 12) - 30
                    s = 12 - i
                    pygame.draw.rect(surf, col,
                                     (int(tx - s), int(ty - s), s * 2, s * 2))
            elif d["special_kind"] == "flurry" and su <= ph < su + act \
                    and self.phase % 6 < 3:
                rect_at(5.2, 15.2, 3.4, 1.6, col)
            elif d["special_kind"] == "projectile" and ph < su:
                chg = ph / max(1, su)
                s = int(8 + chg * 14)
                pygame.draw.rect(surf, col,
                                 (x + f * 44 - s // 2, y - 84 - s // 2, s, s))
        if block:
            pygame.draw.rect(surf, (140, 140, 150),
                             (x + f * 26 - 8, y - 118, 16, 86))
            pygame.draw.rect(surf, (96, 68, 40),
                             (x + f * 26 - 5, y - 114, 10, 78))

        draw_text(surf, self.name_tag, font(20), (255, 255, 255),
                  center=(x, int(self.y) - 176), shadow=1)


def resolve_hit(attacker, foe, a):
    from_dir = 1 if foe.x >= attacker.x else -1
    foe.take_hit(a["dmg"], a["knock"], a["hitstun"], a["lift"],
                 from_dir, attacker)

# ----------------------------------------------------------------------------
# HUD
# ----------------------------------------------------------------------------
def draw_hud(surf, p1, p2, time_left, banner=None):
    f_big = font(64)
    f_name = font(30)
    pygame.draw.rect(surf, (20, 20, 20), (40, 34, 520, 34))
    pygame.draw.rect(surf, (20, 20, 20), (VW - 560, 34, 520, 34))
    col = (232, 58, 58)
    hp1 = int(512 * p1.hp / 100)
    hp2 = int(512 * p2.hp / 100)
    pygame.draw.rect(surf, col, (44, 38, hp1, 26))
    pygame.draw.rect(surf, col, (VW - 44 - hp2, 38, hp2, 26))
    for i in range(1, 10):
        pygame.draw.rect(surf, (30, 30, 30), (44 + i * 51, 38, 2, 26))
        pygame.draw.rect(surf, (30, 30, 30), (VW - 44 - i * 51, 38, 2, 26))
    draw_text(surf, "%s  %s" % (p1.name_tag, p1.defn["name"]), f_name,
              (255, 255, 255), topleft=(44, 74))
    draw_text(surf, "%s  %s" % (p2.defn["name"], p2.name_tag), f_name,
              (255, 255, 255), topright=(VW - 44, 74))
    pygame.draw.rect(surf, (20, 20, 20), (40, 110, 360, 16))
    pygame.draw.rect(surf, (110, 232, 60),
                     (42, 112, int(356 * p1.meter / 100), 12))
    pygame.draw.rect(surf, (20, 20, 20), (VW - 400, 110, 360, 16))
    pygame.draw.rect(surf, (110, 232, 60),
                     (VW - 42 - int(356 * p2.meter / 100), 112,
                      int(356 * p2.meter / 100), 12))
    if p1.meter >= 100:
        draw_text(surf, "SPCL READY!", font(20), (140, 255, 90),
                  topleft=(44, 128))
    if p2.meter >= 100:
        draw_text(surf, "SPCL READY!", font(20), (140, 255, 90),
                  topright=(VW - 44, 128))
    pygame.draw.rect(surf, (20, 20, 20), (VW // 2 - 56, 24, 112, 64))
    tcol = (255, 255, 255) if time_left > 10 else (255, 80, 60)
    draw_text(surf, str(max(0, int(time_left))), f_big, tcol,
              center=(VW // 2, 56))
    for i in range(ROUNDS_TO_WIN):
        draw_heart(surf, 470 + i * 44, 30, p1.rounds > i)
        draw_heart(surf, VW - 482 - i * 44, 30, p2.rounds > i)
    if banner and (banner[0] or banner[1]):
        if banner[0]:
            draw_text(surf, banner[0], font(110), (255, 230, 90),
                      center=(VW // 2, 260))
        if banner[1]:
            draw_text(surf, banner[1], font(50), (255, 255, 255),
                      center=(VW // 2, 340))


def draw_heart(surf, x, y, filled):
    p = (232, 58, 58) if filled else (70, 70, 70)
    pygame.draw.rect(surf, p, (x, y, 12, 12))
    pygame.draw.rect(surf, p, (x + 16, y, 12, 12))
    pygame.draw.rect(surf, p, (x + 2, y + 10, 24, 12))
    pygame.draw.rect(surf, p, (x + 6, y + 20, 16, 8))
    pygame.draw.rect(surf, p, (x + 10, y + 26, 8, 6))


def draw_touch_controls(surf, touch_active):
    f_btn = font(28)
    for name, rect in BTN_DEFS.items():
        active = touch_active.get(name)
        col = lighter(BTN_COLORS[name], 1.6) if active else BTN_COLORS[name]
        tmp = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        tmp.fill((col[0], col[1], col[2], 220 if active else 130))
        pygame.draw.rect(tmp, (255, 255, 255, 120), (0, 0, rect.w, rect.h),
                         3, border_radius=10)
        surf.blit(tmp, rect.topleft)
        draw_text(surf, BTN_LABELS[name], f_btn, (255, 255, 255),
                  center=rect.center, shadow=1)

# ----------------------------------------------------------------------------
# Game
# ----------------------------------------------------------------------------
particles = []
projectiles = []


class Game:
    def __init__(self, autotest=False):
        pygame.init()
        pygame.display.set_caption("Minecraft Street Fighter")
        self.autotest = autotest
        if autotest:
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
            self.screen = pygame.display.set_mode((VW, VH))
        else:
            self.screen = pygame.display.set_mode(
                (VW, VH), pygame.SCALED | pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.state = STATE_TITLE
        self.touch = {k: set() for k in BTN_DEFS}
        self.frame = 0
        self.stage_name = "overworld"
        self.bg = build_stage(self.stage_name)
        self.p1 = None
        self.p2 = None
        self.sel_index = 0
        self.sel_turn = 1
        self.p1_pick = None
        self.p2_pick = None
        self.mode = "1p"
        self.round_no = 1
        self.time_left = ROUND_TIME
        self.phase = "intro"
        self.phase_timer = 0
        self.banner = None
        self.winner = None
        self.shake = 0
        self.autotest_fights = 0
        self.fight_frame = 0

        self.title_btn_1p = pygame.Rect(VW // 2 - 260, 380, 520, 92)
        self.title_btn_2p = pygame.Rect(VW // 2 - 260, 500, 520, 92)
        card_w, card_h, gap = 200, 250, 24
        total = 3 * card_w + 2 * gap
        self.sel_cards = []
        for i in range(len(CHAR_ORDER)):
            row, col = divmod(i, 3)
            sx = VW // 2 - total // 2 + col * (card_w + gap)
            sy = 210 + row * (card_h + 30)
            self.sel_cards.append(pygame.Rect(sx, sy, card_w, card_h))
        self.end_btn = pygame.Rect(VW // 2 - 200, 500, 400, 90)
        self.f_menu = font(56)
        self.f_tiny = font(24)
        self.f_huge = font(120)

    # -- input plumbing -----------------------------------------------------
    def to_virtual(self, px_, py_):
        w, h = self.screen.get_size()
        scale = min(w / VW, h / VH)
        ox, oy = (w - VW * scale) / 2, (h - VH * scale) / 2
        return (px_ - ox) / scale, (py_ - oy) / scale

    def press_at(self, vx, vy, fid):
        if self.state == STATE_TITLE:
            if self.title_btn_1p.collidepoint(vx, vy):
                self.mode = "1p"
                self.start_select()
                return
            if self.title_btn_2p.collidepoint(vx, vy):
                self.mode = "2p"
                self.start_select()
                return
        elif self.state == STATE_SELECT:
            for i, r in enumerate(self.sel_cards):
                if r.collidepoint(vx, vy):
                    self.pick_card(i)
                    return
        elif self.state == STATE_FIGHT and self.phase == "over":
            if self.end_btn.collidepoint(vx, vy):
                self.state = STATE_TITLE
                return
        if self.state == STATE_FIGHT:
            for name, r in BTN_DEFS.items():
                if r.collidepoint(vx, vy):
                    self.touch[name].add(fid)

    def release_fid(self, fid):
        for s in self.touch.values():
            s.discard(fid)

    def touch_pressed(self, name):
        return len(self.touch[name]) > 0

    # -- flow ---------------------------------------------------------------
    def start_select(self):
        self.state = STATE_SELECT
        self.sel_turn = 1
        self.p1_pick = None
        self.p2_pick = None

    def pick_card(self, i):
        if self.sel_turn == 1:
            self.p1_pick = CHAR_ORDER[i]
            self.sel_turn = 2
        else:
            self.p2_pick = CHAR_ORDER[i]
            self.start_match()

    def start_match(self):
        if self.p2_pick is None:
            self.p2_pick = random.choice(
                [k for k in CHAR_ORDER if k != self.p1_pick])
        self.stage_name = random.choice(list(STAGES))
        self.bg = build_stage(self.stage_name)
        self.p1 = Fighter(self.p1_pick, 380, 1, "P1")
        self.p2 = Fighter(self.p2_pick, VW - 380, -1,
                          "P2" if self.mode == "2p" else "CPU")
        self.round_no = 1
        self.state = STATE_FIGHT
        self.start_round()

    def start_round(self):
        self.fight_frame = 0
        for f in (self.p1, self.p2):
            f.hp = 100
            f.meter = 0
            f.state = "idle"
            f.attack = None
            f.vx = f.vy = 0
            f.hurt_timer = 0
            f.flash = 0
            f.phase = 0
        self.p1.x, self.p2.x = 380, VW - 380
        self.p1.y = self.p2.y = GROUND_Y
        self.p1.facing, self.p2.facing = 1, -1
        self.time_left = ROUND_TIME
        self.phase = "intro"
        self.phase_timer = 130
        particles.clear()
        projectiles.clear()
        self.banner = None
        self.winner = None

    # -- update -------------------------------------------------------------
    def update_fight(self):
        self.frame += 1
        self.fight_frame += 1
        keys = pygame.key.get_pressed()
        m1 = {"left": pygame.K_a, "right": pygame.K_d, "jump": pygame.K_w,
              "punch": pygame.K_f, "kick": pygame.K_g,
              "special": pygame.K_h, "block": pygame.K_s}
        m2 = {"left": pygame.K_LEFT, "right": pygame.K_RIGHT,
              "jump": pygame.K_UP, "punch": pygame.K_COMMA,
              "kick": pygame.K_PERIOD, "special": pygame.K_SLASH,
              "block": pygame.K_RSHIFT}
        t1 = {k: self.touch_pressed(k) for k in BTN_DEFS}
        in1 = self.p1.read_inputs(keys, t1, m1)
        if self.autotest:
            in1 = self.p1.ai_inputs(self.p2)
        if self.mode == "2p":
            in2 = self.p2.read_inputs(keys, t1, m2)
        else:
            in2 = self.p2.ai_inputs(self.p1)

        if self.phase == "intro":
            self.phase_timer -= 1
            if self.phase_timer == 100:
                self.banner = ("ROUND %d" % self.round_no, None)
            elif self.phase_timer == 45:
                self.banner = ("FIGHT!", None)
            elif self.phase_timer <= 0:
                self.banner = None
                self.phase = "combat"
        else:
            self.p1.update(in1, self.p2)
            self.p2.update(in2, self.p1)

            if self.p1.state != "ko" and self.p2.state != "ko":
                dx = self.p2.x - self.p1.x
                min_d = 58
                if abs(dx) < min_d:
                    push = (min_d - abs(dx)) / 2 * (1 if dx >= 0 else -1)
                    self.p1.x = clamp(self.p1.x - push, WALL_L, WALL_R)
                    self.p2.x = clamp(self.p2.x + push, WALL_L, WALL_R)

            for pr in projectiles:
                pr.update()
                foe = self.p2 if pr.owner is self.p1 else self.p1
                if not pr.dead and foe.state != "ko" and \
                        pr.rect().colliderect(foe.hurtbox()):
                    from_dir = 1 if foe.x >= pr.owner.x else -1
                    foe.take_hit(pr.dmg, pr.knock, pr.hitstun, pr.lift,
                                 from_dir, pr.owner)
                    pr.dead = True
                    self.shake = 10
                    if foe.hp <= 0:
                        self.on_ko(foe)
            projectiles[:] = [p for p in projectiles if not p.dead]

            for pt in particles:
                pt.update()
            particles[:] = [p for p in particles if p.life > 0]

            if self.phase == "combat":
                self.time_left -= 1 / FPS
                if self.p1.hp <= 0:
                    self.on_ko(self.p1)
                elif self.p2.hp <= 0:
                    self.on_ko(self.p2)
                elif self.time_left <= 0:
                    self.on_time_up()
            elif self.phase == "ko":
                self.phase_timer -= 1
                if self.phase_timer <= 0:
                    self.next_after_round()

        if self.shake:
            self.shake -= 1

        if self.autotest and self.fight_frame % 600 == 0:
            print("frame %d P1(%s)=%dhp P2(%s)=%dhp phase=%s" % (
                self.fight_frame, self.p1.kind, self.p1.hp, self.p2.kind,
                self.p2.hp, self.phase))

    def on_ko(self, loser):
        if self.phase != "combat":
            return
        self.phase = "ko"
        self.phase_timer = 140
        self.shake = 16
        winner = self.p1 if loser is self.p2 else self.p2
        winner.rounds += 1
        perfect = winner.hp == 100
        self.banner = ("K.O.!", "%s WINS THE ROUND%s" % (
            winner.name_tag, " - PERFECT!" if perfect else ""))
        for _ in range(40):
            particles.append(Particle(
                loser.x, loser.y - random.randint(10, 120),
                random.choice([(200, 40, 40), (255, 200, 60),
                               (255, 255, 255)]),
                random.uniform(-6, 6), random.uniform(-8, -1), 50,
                random.randint(5, 10)))

    def on_time_up(self):
        self.phase = "ko"
        self.phase_timer = 140
        if self.p1.hp == self.p2.hp:
            self.banner = ("TIME UP", "DRAW - FIGHT AGAIN!")
        else:
            w = self.p1 if self.p1.hp > self.p2.hp else self.p2
            w.rounds += 1
            self.banner = ("TIME UP", "%s WINS THE ROUND" % w.name_tag)

    def next_after_round(self):
        if self.p1.rounds >= ROUNDS_TO_WIN or self.p2.rounds >= ROUNDS_TO_WIN:
            self.phase = "over"
            self.winner = self.p1 if self.p1.rounds > self.p2.rounds else self.p2
            if self.mode == "1p":
                msg = "YOU WIN!" if self.winner is self.p1 else "CPU WINS..."
            else:
                msg = "PLAYER 1 WINS!" if self.winner is self.p1 \
                    else "PLAYER 2 WINS!"
            self.banner = ("", msg)
        else:
            self.round_no += 1
            self.start_round()

    # -- drawing ------------------------------------------------------------
    def draw_fight(self):
        surf = self.screen
        ox = oy = 0
        if self.shake:
            ox = random.randint(-self.shake // 2, self.shake // 2)
            oy = random.randint(-self.shake // 3, self.shake // 3)
        surf.fill((0, 0, 0))
        surf.blit(self.bg, (ox, oy))
        for f in sorted((self.p1, self.p2), key=lambda f_: f_.y):
            f.draw(surf)
        for pr in projectiles:
            pr.draw(surf)
        for pt in particles:
            pt.draw(surf)
        draw_hud(surf, self.p1, self.p2, self.time_left, self.banner)
        draw_touch_controls(surf,
                            {k: len(v) > 0 for k, v in self.touch.items()})
        if self.phase == "over":
            dim = pygame.Surface((VW, VH), pygame.SRCALPHA)
            dim.fill((0, 0, 0, 150))
            surf.blit(dim, (0, 0))
            if self.banner and self.banner[1]:
                draw_text(surf, self.banner[1], font(96), (255, 230, 90),
                          center=(VW // 2, 300))
            if self.winner:
                draw_text(surf, "%s (%s) WINS THE MATCH" %
                          (self.winner.name_tag, self.winner.defn["name"]),
                          font(44), (255, 255, 255), center=(VW // 2, 380))
            tmp = pygame.Surface((self.end_btn.w, self.end_btn.h),
                                 pygame.SRCALPHA)
            tmp.fill((90, 160, 90, 230))
            surf.blit(tmp, self.end_btn.topleft)
            draw_text(surf, "MAIN MENU", font(40), (255, 255, 255),
                      center=self.end_btn.center)

    def draw_title(self):
        surf = self.screen
        surf.blit(self.bg, (0, 0))
        dim = pygame.Surface((VW, VH), pygame.SRCALPHA)
        dim.fill((10, 10, 30, 120))
        surf.blit(dim, (0, 0))
        draw_text(surf, "MINECRAFT", self.f_huge, (120, 232, 90),
                  center=(VW // 2, 170))
        draw_text(surf, "STREET FIGHTER", font(90), (255, 230, 90),
                  center=(VW // 2, 270))
        for rect, label in ((self.title_btn_1p, "1 PLAYER  (VS CPU)"),
                            (self.title_btn_2p, "2 PLAYERS (SAME SCREEN)")):
            tmp = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            tmp.fill((60, 120, 60, 220))
            pygame.draw.rect(tmp, (255, 255, 255, 140),
                             (0, 0, rect.w, rect.h), 4, border_radius=8)
            surf.blit(tmp, rect.topleft)
            draw_text(surf, label, self.f_menu, (255, 255, 255),
                      center=rect.center)
        draw_text(surf, "TOUCH THE BUTTONS OR USE THE KEYBOARD", self.f_tiny,
                  (220, 220, 220), center=(VW // 2, 640))
        draw_text(surf, "P1:  A/D move   W jump   S block   F punch   G kick   H special",
                  self.f_tiny, (180, 200, 230), center=(VW // 2, 676))
        draw_text(surf, "P2:  ARROWS move/jump   , punch   . kick   / special   R-SHIFT block",
                  self.f_tiny, (180, 200, 230), center=(VW // 2, 704))

    def draw_select(self):
        surf = self.screen
        surf.blit(self.bg, (0, 0))
        dim = pygame.Surface((VW, VH), pygame.SRCALPHA)
        dim.fill((10, 10, 30, 140))
        surf.blit(dim, (0, 0))
        if self.sel_turn == 1:
            who, col = "P1 - CHOOSE YOUR FIGHTER", (120, 200, 255)
        elif self.mode == "1p":
            who, col = "CHOOSE YOUR OPPONENT (CPU)", (255, 160, 160)
        else:
            who, col = "P2 - CHOOSE YOUR FIGHTER", (255, 170, 120)
        draw_text(surf, who, font(56), col, center=(VW // 2, 90))
        draw_text(surf, "TAP A CHARACTER", self.f_tiny, (220, 220, 220),
                  center=(VW // 2, 150))
        f_card = font(30)
        f_title = font(20)
        for kind, rect in zip(CHAR_ORDER, self.sel_cards):
            d = CHAR_DEFS[kind]
            tmp = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            tmp.fill((40, 44, 60, 235))
            pygame.draw.rect(tmp, (*d["shirt"], 255), (0, 0, rect.w, rect.h),
                             4, border_radius=8)
            surf.blit(tmp, rect.topleft)
            mini = pygame.Surface((110, 150), pygame.SRCALPHA)
            self.draw_portrait(mini, kind)
            surf.blit(mini, (rect.centerx - 55, rect.y + 18))
            draw_text(surf, d["name"], f_card, (255, 255, 255),
                      center=(rect.centerx, rect.y + 186))
            draw_text(surf, d["title"], f_title, (200, 210, 230),
                      center=(rect.centerx, rect.y + 212))
            spd = "SPD " + "#" * int(round(d["speed"] * 1.6))
            pwr = "PWR " + "#" * int(round(d["power"] * 8))
            draw_text(surf, spd, f_title, (140, 255, 140),
                      center=(rect.centerx, rect.y + 232))
            draw_text(surf, pwr, f_title, (255, 200, 120),
                      center=(rect.centerx, rect.y + 232 - 18))

    def draw_portrait(self, surf, kind):
        d = CHAR_DEFS[kind]
        u = 6
        bx, by = 20, 6
        pygame.draw.rect(surf, d["shirt"], (bx + u, by + 6 * u, 4 * u, 5 * u))
        pygame.draw.rect(surf, d["pants"],
                         (bx + int(1.4 * u), by + 11 * u, int(1.6 * u), 6 * u))
        pygame.draw.rect(surf, d["pants"],
                         (bx + int(3.4 * u), by + 11 * u, int(1.6 * u), 6 * u))
        pygame.draw.rect(surf, d["shoes"],
                         (bx + int(1.4 * u), by + 17 * u, int(1.6 * u), u))
        pygame.draw.rect(surf, d["shoes"],
                         (bx + int(3.4 * u), by + 17 * u, int(1.6 * u), u))
        if d["arms"]:
            pygame.draw.rect(surf, d["skin"], (bx, by + 6 * u, u, int(4.6 * u)))
            pygame.draw.rect(surf, d["skin"],
                             (bx + 5 * u, by + 6 * u, u, int(4.6 * u)))
        pygame.draw.rect(surf, d["skin"],
                         (bx + int(1.2 * u), by + int(0.6 * u),
                          int(3.6 * u), int(3.6 * u)))
        pygame.draw.rect(surf, d["hair"],
                         (bx + int(1.2 * u), by + int(0.6 * u),
                          int(3.6 * u), int(0.9 * u)))
        if kind == "creeper":
            pygame.draw.rect(surf, (0, 0, 0),
                             (bx + int(1.6 * u), by + int(1.8 * u), u, u))
            pygame.draw.rect(surf, (0, 0, 0),
                             (bx + int(3.4 * u), by + int(1.8 * u), u, u))
            pygame.draw.rect(surf, (0, 0, 0),
                             (bx + int(2.5 * u), by + int(2.9 * u), u,
                              int(1.5 * u)))
        else:
            pygame.draw.rect(surf, d["eyes"],
                             (bx + int(1.7 * u), by + int(2.1 * u),
                              int(0.9 * u), int(0.7 * u)))
            pygame.draw.rect(surf, d["pupils"],
                             (bx + int(3.4 * u), by + int(2.1 * u),
                              int(0.7 * u), int(0.7 * u)))

    def draw_match_end(self):
        surf = self.screen
        surf.blit(self.bg, (0, 0))
        dim = pygame.Surface((VW, VH), pygame.SRCALPHA)
        dim.fill((0, 0, 20, 170))
        surf.blit(dim, (0, 0))
        draw_text(surf, "GAME OVER", self.f_huge, (255, 230, 90),
                  center=(VW // 2, 240))
        draw_text(surf, "TAP TO RETURN TO TITLE", self.f_menu, (255, 255, 255),
                  center=(VW // 2, 420))

    def draw(self):
        if self.state == STATE_TITLE:
            self.draw_title()
        elif self.state == STATE_SELECT:
            self.draw_select()
        elif self.state == STATE_FIGHT:
            self.draw_fight()
        else:
            self.draw_match_end()
        pygame.display.flip()

    # -- main loop ----------------------------------------------------------
    def run(self):
        running = True
        while running:
            self.clock.tick(0 if self.autotest else FPS)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.KEYDOWN:
                    self.on_key(e)
                elif e.type == pygame.MOUSEBUTTONDOWN:
                    vx, vy = self.to_virtual(*e.pos)
                    self.press_at(vx, vy, "mouse")
                elif e.type == pygame.MOUSEBUTTONUP:
                    self.release_fid("mouse")
                elif e.type == pygame.FINGERDOWN:
                    vx, vy = self.to_virtual(
                        e.x * self.screen.get_width(),
                        e.y * self.screen.get_height())
                    self.press_at(vx, vy, e.finger_id)
                elif e.type == pygame.FINGERUP:
                    self.release_fid(e.finger_id)

            if self.state == STATE_FIGHT:
                self.update_fight()
            if self.autotest:
                self.autotest_tick()
            self.draw()

    def on_key(self, e):
        if e.key == pygame.K_ESCAPE:
            if self.state == STATE_FIGHT:
                self.state = STATE_TITLE
            elif self.state == STATE_SELECT:
                if self.sel_turn == 2:
                    self.sel_turn = 1
                    self.p1_pick = None
                else:
                    self.state = STATE_TITLE
            else:
                pygame.event.post(pygame.event.Event(pygame.QUIT))
            return
        if self.state == STATE_TITLE and e.key in (pygame.K_RETURN,
                                                   pygame.K_SPACE):
            self.mode = "1p"
            self.start_select()
        elif self.state == STATE_SELECT:
            if e.key in (pygame.K_RIGHT, pygame.K_d):
                self.sel_index = min(len(CHAR_ORDER) - 1, self.sel_index + 1)
            elif e.key in (pygame.K_LEFT, pygame.K_a):
                self.sel_index = max(0, self.sel_index - 1)
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                self.sel_index = min(len(CHAR_ORDER) - 1, self.sel_index + 3)
            elif e.key in (pygame.K_UP, pygame.K_w):
                self.sel_index = max(0, self.sel_index - 3)
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_f,
                           pygame.K_COMMA):
                self.pick_card(self.sel_index)
        elif self.state == STATE_FIGHT and self.phase == "over" and \
                e.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.state = STATE_TITLE

    def autotest_tick(self):
        if self.state == STATE_TITLE:
            self.mode = "1p"
            self.p1_pick = random.choice(CHAR_ORDER)
            self.p2_pick = random.choice(
                [k for k in CHAR_ORDER if k != self.p1_pick])
            self.start_match()
            self.autotest_fights += 1
        elif self.state == STATE_FIGHT:
            if self.phase == "over":
                print("FIGHT %d RESULT: winner=%s (%s), rounds P1=%d P2=%d"
                      % (self.autotest_fights, self.winner.name_tag,
                         self.winner.kind, self.p1.rounds, self.p2.rounds))
                self.state = STATE_TITLE
            elif self.fight_frame > 60 * 120:
                print("FIGHT %d TIMEOUT: phase=%s p1=%s p2=%s" %
                      (self.autotest_fights, self.phase,
                       self.p1.state, self.p2.state))
                self.state = STATE_TITLE
        if self.autotest_fights >= 6 and self.state == STATE_TITLE:
            print("AUTOTEST DONE: %d fights, %d frames" %
                  (self.autotest_fights, self.frame))
            pygame.event.post(pygame.event.Event(pygame.QUIT))


def main():
    autotest = "--autotest" in sys.argv
    Game(autotest=autotest).run()


if __name__ == "__main__":
    main()
