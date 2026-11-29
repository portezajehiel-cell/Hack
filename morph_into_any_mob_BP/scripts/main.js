import { world, system } from "@minecraft/server";

const WAND_ID = "minecraft:stick";
const WAND_NAME = "§aMorph Wand";
const morphs = new Map(); // playerId -> { disguiseId, typeId }

function fail(player, msg) {
  try { player.sendMessage(`§c${msg}`); } catch {}
}

function isValidMobName(raw) {
  return /^[a-z0-9_]+(:[a-z0-9_]+)?$/.test(raw);
}

function spawnDisguise(player, typeId) {
  const ent = player.dimension.spawnEntity(typeId, player.location);
  ent.nameTag = " ";
  const movement = ent.getComponent("minecraft:movement");
  try { movement?.setCurrentValue(0); } catch {}
  return ent;
}

function refreshDisguise(ent) {
  try { ent.getComponent("minecraft:movement")?.setCurrentValue(0); } catch {}
  try {
    ent.getComponent("minecraft:health")?.resetToMaxValue();
  } catch {}
  try {
    ent.addEffect("resistance", 60, { amplifier: 250, showParticles: false });
  } catch {}
  try {
    ent.addEffect("fire_resistance", 60, { amplifier: 0, showParticles: false });
  } catch {}
}

function morph(player, rawName) {
  if (!rawName || !isValidMobName(rawName)) {
    fail(player, "Invalid mob name. Try: /scriptevent morph:creeper");
    return;
  }
  const typeId = rawName.includes(":") ? rawName : `minecraft:${rawName}`;

  let ent;
  try {
    ent = spawnDisguise(player, typeId);
  } catch {
    fail(player, `§e${typeId}§c could not be spawned (invalid id or not spawnable).`);
    return;
  }

  unmorph(player, true);

  player.addEffect("invisibility", 60, { amplifier: 0, showParticles: false });
  morphs.set(player.id, { disguiseId: ent.id, typeId });
  player.sendMessage(`§aYou morphed into §e${typeId}§a! Sneak + use the Morph Wand to change back.`);
}

function unmorph(player, silent = false) {
  const data = morphs.get(player.id);
  if (!data) {
    if (!silent) fail(player, "You are not morphed.");
    return;
  }
  morphs.delete(player.id);
  try {
    const ent = player.dimension.getEntity(data.disguiseId);
    ent?.remove();
  } catch {}
  try { player.removeEffect("invisibility"); } catch {}
  if (!silent) player.sendMessage("§aYou unmorphed.");
}

function tryGetEntity(dimension, id) {
  try { return dimension.getEntity(id); } catch { return undefined; }
}

world.afterEvents.itemUse.subscribe((ev) => {
  const player = ev.source;
  if (!player || player.typeId !== "minecraft:player") return;
  const item = ev.itemStack;
  if (!item || item.typeId !== WAND_ID) return;
  if (item.nameTag !== WAND_NAME) return;

  if (player.isSneaking) {
    unmorph(player);
  } else {
    player.sendMessage(
      "§7Usage: hold the wand and run §e/scriptevent morph:<mob>§7 (e.g. §e/scriptevent morph:creeper§7). Sneak + use to unmorph."
    );
  }
});

system.afterEvents.scriptEventReceive.subscribe((ev) => {
  if (!ev.id.startsWith("morph:")) return;
  const player = ev.sourceEntity;
  if (!player || player.typeId !== "minecraft:player") return;
  const sub = ev.id.slice("morph:".length);
  const arg = (ev.message || "").trim().toLowerCase();

  if (sub === "wand") {
    const inv = player.getComponent("minecraft:inventory");
    const container = inv?.container;
    if (!container) return;
    for (let i = 0; i < container.size; i++) {
      const it = container.getItem(i);
      if (it && it.typeId === WAND_ID) {
        it.nameTag = WAND_NAME;
        container.setItem(i, it);
        player.sendMessage("§aYour held stick is now a Morph Wand.");
        return;
      }
    }
    fail(player, "Put a stick in your inventory first.");
    return;
  }

  if (sub === "off" || arg === "off") {
    unmorph(player);
    return;
  }
  if (sub === "list") {
    player.sendMessage("§7Examples: creeper, zombie, skeleton, spider, enderman, blaze, villager, wolf, axolotl, warden, ender_dragon, wither");
    return;
  }
  if (sub === "set" || sub === "mob" || sub === "as") {
    morph(player, arg);
    return;
  }
  morph(player, sub === "morph" ? arg : sub || arg);
});

system.runInterval(() => {
  for (const [playerId, data] of morphs) {
    const player = world.getAllPlayers().find((p) => p.id === playerId);
    if (!player) {
      morphs.delete(playerId);
      continue;
    }
    let ent = tryGetEntity(player.dimension, data.disguiseId);
    if (!ent || !ent.isValid()) {
      try {
        ent = spawnDisguise(player, data.typeId);
        data.disguiseId = ent.id;
      } catch {
        continue;
      }
    }
    try {
      ent.teleport(player.location, {
        dimension: player.dimension,
        rotation: player.getRotation(),
        keepVelocity: false
      });
    } catch {}
    refreshDisguise(ent);
    try {
      player.addEffect("invisibility", 60, { amplifier: 0, showParticles: false });
    } catch {}
  }
}, 1);

world.afterEvents.playerLeave.subscribe((ev) => {
  const data = morphs.get(ev.playerId);
  if (!data) return;
  morphs.delete(ev.playerId);
  for (const dimId of ["minecraft:overworld", "minecraft:nether", "minecraft:the_end"]) {
    try {
      const dim = world.getDimension(dimId);
      const ent = tryGetEntity(dim, data.disguiseId);
      if (ent && ent.isValid()) {
        ent.remove();
        return;
      }
    } catch {}
  }
});
