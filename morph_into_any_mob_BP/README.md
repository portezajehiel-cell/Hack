# Morph Into Any Mob (Minecraft Bedrock Addon)

A behavior pack that lets you disguise yourself as almost any mob using the Script API.

## Install

1. Take `morph_into_any_mob.mcaddon` and double-click it — Minecraft should open and import it automatically.
   - Manual option: copy the `morph_into_any_mob_BP` folder into `development_behavior_packs` inside `com.mojang`.
2. Create or edit a world → **Behavior Packs** → activate **Morph Into Any Mob**.
3. Enable **Beta APIs** experiment for the world (required for the Script API).

## How to use (in game, needs cheats enabled)

| Action | Command |
|---|---|
| Get a Morph Wand (renames a stick in your inventory) | `/scriptevent morph:wand` |
| Morph into a mob | `/scriptevent morph:creeper` (or `morph:set minecraft:zombie`) |
| Unmorph | `/scriptevent morph:off`, or sneak + use the wand |
| See example mobs | `/scriptevent morph:list` |

Anything the game can `summon` works: `zombie`, `skeleton`, `creeper`, `spider`, `enderman`, `blaze`, `axolotl`, `villager`, `wolf`, `warden`, even `ender_dragon` and `wither`.

## How it works

When you morph, the addon spawns the chosen mob at your position, freezes its AI movement,
makes it nearly invulnerable, and teleports it to you every tick while you are kept
invisible — so the mob appears to be you.

## Known limitations (Bedrock engine limits)

- Your hitbox, reach, and health stay the player's; the disguise is visual only.
- The disguise mob has a blank name tag and no AI, so some mobs (e.g. Ghast) may show idle animations.
- First-person view is unchanged (you can't see your own disguise body).
- Flying mobs like bats may jitter slightly due to their internal hover logic.
