# Minecraft Street Fighter

A 2D, Street-Fighter-style fighting game with a Minecraft theme, written in
Python + pygame. Blocky fighters, health bars, best-of-3 rounds, specials,
projectiles, and full multi-touch on-screen controls for mobile.

![genre](https://img.shields.io/badge/genre-fighting-blue) ![engine](https://img.shields.io/badge/engine-pygame-green)

## Features

- **6 fighters**: Steve, Alex, Creeper, Zombie, Skeleton, Enderman — each with
  unique speed/power and a signature special move:
  - Steve — *Diamond Slash* (melee arc)
  - Alex — *Emerald Smash* (launcher)
  - Creeper — *Fuse Blast* (explosive projectile)
  - Zombie — *Rotten Rally* (3-hit flurry)
  - Skeleton — *Bone Arrow* (fast projectile)
  - Enderman — *Teleport Strike* (warps behind you)
- Best-of-3 rounds, 60-second timer, K.O. banners, PERFECT bonuses
- Super meter that fills as you fight; unleash specials at 100%
- Punch, kick, jump, and block (blocking cuts damage to ~15%)
- 3 stages: Overworld, Nether, The End — all drawn with pure blocky pixels
- 1 Player vs CPU or 2 Players on one screen
- Multi-touch on-screen controls (built for phones/tablets)

## Run on desktop

```bash
pip install pygame
python main.py
```

Keyboard (P1): **A/D** move, **W** jump, **S** block, **F** punch, **G** kick,
**H** special.  Keyboard (P2): **Arrows** move/jump, **,** punch, **.** kick,
**/** special, **Right Shift** block.

## Run on mobile (Android)

1. Install **Pydroid 3** (or Termux) from the Play Store / F-Droid.
2. In Pydroid: Pip tab → install `pygame`.
3. Copy `main.py` onto the device and open it in Pydroid, then Run.
   Rotate to landscape for the best layout.

No assets needed — every sprite, stage, and effect is drawn with code, so the
whole game is a single file you can drop on a phone.

## Headless self-test

Simulates 6 full CPU-vs-CPU matches (no window required):

```bash
python main.py --autotest
```
