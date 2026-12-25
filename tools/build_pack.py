#!/usr/bin/env python3
"""Build the 26.3 datapack (magic-datapack/).

Input: .work/data/loot_table/entities/*.json  (vanilla 26.3 tables, see fetch_vanilla.py)
Output: magic-datapack/ + magic-datapack.zip
"""
import json
import os
import shutil
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VANILLA = os.path.join(ROOT, ".work", "data", "loot_table", "entities")
OUT = os.path.join(ROOT, "magic-datapack")
ZIP = os.path.join(ROOT, "magic-datapack.zip")

# monster-category hostiles in 26.3 (neutral-but-monster mobs included: enderman,
# piglin, zombified_piglin; bosses use a separate pool)
HOSTILE = [
    "blaze", "bogged", "breeze", "camel_husk", "cave_spider", "creaking", "creeper",
    "drowned", "elder_guardian", "enderman", "endermite", "evoker", "ghast", "giant",
    "guardian", "hoglin", "husk", "illusioner", "magma_cube", "parched", "phantom",
    "piglin", "piglin_brute", "pillager", "ravager", "shulker", "silverfish",
    "skeleton", "slime", "spider", "stray", "sulfur_cube", "vex", "vindicator",
    "warden", "witch", "wither_skeleton", "zoglin", "zombie", "zombie_nautilus",
    "zombie_villager", "zombified_piglin",
]
BOSS = ["wither", "ender_dragon"]

ESSENCE_BASE = "minecraft:command_block_minecart"  # creative-only, unobtainable in survival,
# not placeable as a block, can break blocks normally (debug_stick cannot: its
# canDestroyBlock is hardcoded to false), inert except right-click on rails.

ESSENCE = {
    "minecraft:item_name": {"text": "魔法原质", "color": "light_purple"},
    "minecraft:lore": [
        {"text": "凝聚的原始魔力", "color": "gray", "italic": False}
    ],
    "minecraft:custom_data": {"magic:essence": 1},
    "minecraft:max_stack_size": 64,
    "minecraft:item_model": "minecraft:amethyst_shard",
    "minecraft:enchantment_glint_override": True,
    "minecraft:rarity": "rare",
}

BOOK = {
    "minecraft:item_name": {"text": "空的附魔书", "color": "light_purple"},
    "minecraft:lore": [
        {"text": "尚未铭刻任何附魔", "color": "dark_gray", "italic": False}
    ],
    "minecraft:custom_data": {"magic:blank_book": 1},
    "minecraft:enchantment_glint_override": True,
}

# "secret bread": data packs cannot add item ids, so it is minecraft:bread with
# a component patch. 26.3 food component `saturation` is the absolute number of
# saturation points restored (FoodData.eat adds it as-is), NOT the pre-1.21.2
# modifier that was multiplied by nutrition * 2.
SECRET_BREAD = {
    "minecraft:item_name": {"text": "秘制面包", "color": "gold"},
    "minecraft:lore": [
        {"text": "八种珍馐与原始魔力的结晶", "color": "gray", "italic": False}
    ],
    "minecraft:custom_data": {"magic:secret_bread": 1},
    "minecraft:food": {"nutrition": 15, "saturation": 15.0, "can_always_eat": False},
    "minecraft:item_model": "minecraft:bread",
    "minecraft:enchantment_glint_override": True,
    "minecraft:rarity": "epic",
}

# ring around the essence, in recipe row-major order
SECRET_BREAD_RING = {
    "P": "minecraft:golden_apple",
    "C": "minecraft:golden_carrot",
    "S": "minecraft:cooked_beef",
    "M": "minecraft:cooked_mutton",
    "O": "minecraft:cooked_porkchop",
    "F": "#minecraft:fishes",
    "B": "minecraft:bread",
    "W": "minecraft:suspicious_stew",
}

# 8 swords around a blank book -> sharpness book of that level
SHARPNESS_RECIPES = [
    ("copper_sword", 1),
    ("iron_sword", 2),
    ("golden_sword", 3),
    ("diamond_sword", 4),
    ("netherite_sword", 5),
]

# blank book centre; top = any fish, left = ink sac, right = kelp,
# bottom = glass bottle (respiration) or any pickaxe (aqua affinity)
AQUATIC_RECIPES = [
    ("respiration_book", "G", "minecraft:glass_bottle", {"minecraft:respiration": 1}),
    ("aqua_affinity_book", "P", "#minecraft:pickaxes", {"minecraft:aqua_affinity": 1}),
]

# one unlock advancement per recipe, vanilla style: complete when the player
# obtains the matching item (tags allowed)
UNLOCK_RULES = [
    ("magic:blank_enchanted_book", "minecraft:command_block_minecart"),
    ("magic:sharpness_book_1", "minecraft:copper_sword"),
    ("magic:sharpness_book_2", "minecraft:iron_sword"),
    ("magic:sharpness_book_3", "minecraft:golden_sword"),
    ("magic:sharpness_book_4", "minecraft:diamond_sword"),
    ("magic:sharpness_book_5", "minecraft:netherite_sword"),
    ("magic:respiration_book", "#minecraft:fishes"),
    ("magic:aqua_affinity_book", "#minecraft:pickaxes"),
    ("magic:anvil", "minecraft:iron_block"),
    ("magic:looting_book", "minecraft:gunpowder"),
    ("magic:secret_bread", "minecraft:golden_apple"),
]



def components_ingredient(item, components):
    """NeoForge data-component ingredient (neoforge:components).

    Matches item id + exact values for the listed components, and its display()
    hands the recipe book / JEI the full component stack, so viewers show the
    real custom item instead of the bare base item.
    """
    return {
        "neoforge:ingredient_type": "neoforge:components",
        "items": item,
        "components": components,
    }

def essence_entry(count):
    return {
        "type": "minecraft:item",
        "name": ESSENCE_BASE,
        "modifier": [
            {"type": "minecraft:set_count", "count": count},
            {"type": "minecraft:set_components", "components": ESSENCE},
        ],
    }


def normal_pool():
    return {
        "rolls": 1,
        "condition": {
            "type": "minecraft:any_of",
            "terms": [
                {
                    "type": "minecraft:all_of",
                    "terms": [
                        {"type": "minecraft:killed_by_player"},
                        {
                            "type": "minecraft:random_chance_with_enchanted_bonus",
                            "enchantment": "minecraft:looting",
                            "unenchanted_chance": 0.20,
                            "enchanted_chance": {
                                "type": "minecraft:linear",
                                "base": 0.25,
                                "per_level_above_first": 0.05,
                            },
                        },
                    ],
                },
                {
                    "type": "minecraft:entity_scores",
                    "entity": "attacking_player",
                    "scores": {"magic_debug": 1},
                },
            ],
        },
        "entries": [
            essence_entry({"type": "minecraft:uniform", "min": 1, "max": 3})
        ],
    }


def boss_pool():
    return {
        "rolls": 1,
        "condition": {"type": "minecraft:killed_by_player"},
        "entries": [essence_entry(8)],
    }


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")


def write_mcfunction(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def build_loot_tables():
    missing = [m for m in HOSTILE + BOSS if not os.path.exists(os.path.join(VANILLA, m + ".json"))]
    if missing:
        raise SystemExit("missing vanilla tables: %s" % missing)

    dst = os.path.join(OUT, "data", "minecraft", "loot_table", "entities")
    os.makedirs(dst, exist_ok=True)

    for mob in HOSTILE + BOSS:
        with open(os.path.join(VANILLA, mob + ".json"), encoding="utf-8") as f:
            table = json.load(f)
        table.setdefault("pools", []).append(boss_pool() if mob in BOSS else normal_pool())
        write_json(os.path.join(dst, mob + ".json"), table)
    return len(HOSTILE), len(BOSS)


def build_static():
    # --- sharpness books -------------------------------------------------
    # NB: recipe ingredients match by item id only, so the centre accepts any
    # minecraft:enchanted_book (blank or already enchanted), not just ours.
    for sword, level in SHARPNESS_RECIPES:
        write_json(
            os.path.join(OUT, "data", "magic", "recipe", "sharpness_book_%d.json" % level),
            {
                "type": "minecraft:crafting_shaped",
                "category": "misc",
                "group": "magic_sharpness_books",
                "pattern": ["SSS", "SBS", "SSS"],
                "key": {"S": "minecraft:" + sword, "B": components_ingredient("minecraft:enchanted_book", BOOK)},
                "result": {
                    "id": "minecraft:enchanted_book",
                    "count": 1,
                    "components": {
                        "minecraft:stored_enchantments": {"minecraft:sharpness": level}
                    },
                },
            },
        )
    # --- aquatic enchantment books ---------------------------------------
    for name, bottom_key, bottom, enchantments in AQUATIC_RECIPES:
        write_json(
            os.path.join(OUT, "data", "magic", "recipe", name + ".json"),
            {
                "type": "minecraft:crafting_shaped",
                "category": "misc",
                "pattern": [" F ", "IBK", " %s " % bottom_key],
                "key": {
                    "F": "#minecraft:fishes",
                    "I": "minecraft:ink_sac",
                    "K": "minecraft:kelp",
                    "B": components_ingredient("minecraft:enchanted_book", BOOK),
                    bottom_key: bottom,
                },
                "result": {
                    "id": "minecraft:enchanted_book",
                    "count": 1,
                    "components": {"minecraft:stored_enchantments": enchantments},
                },
            },
        )
    # recipes only appear in the vanilla recipe book once unlocked, and vanilla
    # unlocks them from advancement rewards. One advancement per recipe: it
    # completes when the player obtains the matching ingredient.
    for recipe_id, unlock_item in UNLOCK_RULES:
        name = "unlock_" + recipe_id.split(":")[1]
        write_json(
            os.path.join(OUT, "data", "magic", "advancement", name + ".json"),
            {
                "criteria": {
                    "has_item": {
                        "trigger": "minecraft:inventory_changed",
                        "conditions": {"items": [{"items": unlock_item}]},
                    },
                    "has_the_recipe": {
                        "trigger": "minecraft:recipe_unlocked",
                        "conditions": {"recipes": recipe_id},
                    },
                },
                "requirements": [["has_item", "has_the_recipe"]],
                "rewards": {"recipes": [recipe_id]},
            },
        )
    write_json(
        os.path.join(OUT, "pack.mcmeta"),
        {"pack": {"description": "魔法原质", "min_format": [121, 0], "max_format": [121, 0]}},
    )
    write_json(
        os.path.join(OUT, "data", "magic", "recipe", "blank_enchanted_book.json"),
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["EEE", "EBE", "EEE"],
            "key": {"E": components_ingredient(ESSENCE_BASE, ESSENCE), "B": "minecraft:book"},
            "result": {"id": "minecraft:enchanted_book", "count": 1, "components": BOOK},
        },
    )
    # blank book centre, ring of mob drops + any sword -> looting I
    # P powder, B bone, A arrow / T thread, E eye / F flesh, M membrane, W weapon
    write_json(
        os.path.join(OUT, "data", "magic", "recipe", "looting_book.json"),
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["PBA", "TKE", "FMW"],
            "key": {
                "P": "minecraft:gunpowder",
                "B": "minecraft:bone",
                "A": "minecraft:arrow",
                "T": "minecraft:string",
                "E": "minecraft:spider_eye",
                "F": "minecraft:rotten_flesh",
                "M": "minecraft:phantom_membrane",
                "W": "#minecraft:swords",
                "K": components_ingredient("minecraft:enchanted_book", BOOK),
            },
            "result": {
                "id": "minecraft:enchanted_book",
                "count": 1,
                "components": {"minecraft:stored_enchantments": {"minecraft:looting": 1}},
            },
        },
    )
    # one iron block in the centre, essence ring around it -> anvil
    write_json(
        os.path.join(OUT, "data", "magic", "recipe", "anvil.json"),
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["EEE", "EIE", "EEE"],
            "key": {"E": components_ingredient(ESSENCE_BASE, ESSENCE), "I": "minecraft:iron_block"},
            "result": {"id": "minecraft:anvil", "count": 1},
        },
    )
    # secret bread: essence in the centre, eight delicacies around it
    write_json(
        os.path.join(OUT, "data", "magic", "recipe", "secret_bread.json"),
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["PCS", "MEO", "FBW"],
            # NB: the bread slot matches any minecraft:bread by id; a data
            # component ingredient can require a component to be present but
            # never absent, so a secret bread also fits this slot (net loss).
            "key": {**SECRET_BREAD_RING, "E": components_ingredient(ESSENCE_BASE, ESSENCE)},
            "result": {"id": "minecraft:bread", "count": 1, "components": SECRET_BREAD},
        },
    )
    # eating it once permanently raises max health by 4 hearts. Advancement
    # criteria complete only once, which is exactly the "only once" rule.
    write_json(
        os.path.join(OUT, "data", "magic", "advancement", "secret_bread.json"),
        {
            "criteria": {
                "ate_secret_bread": {
                    "trigger": "minecraft:consume_item",
                    "conditions": {
                        "item": {
                            "items": "minecraft:bread",
                            "components": {"minecraft:custom_data": {"magic:secret_bread": 1}},
                        }
                    },
                }
            },
            "rewards": {"function": "magic:secret_bread/bonus"},
        },
    )
    # base value instead of a modifier: ServerPlayer.restoreFrom(..., false) on
    # death respawn only copies base values, so a modifier would be wiped.
    write_mcfunction(
        os.path.join(OUT, "data", "magic", "function", "secret_bread", "bonus.mcfunction"),
        [
            "# 20 (vanilla base max health) + 8 = 28 -> 14 hearts, i.e. +4 hearts",
            "attribute @s minecraft:max_health base set 28",
        ],
    )
    # functions must be .mcfunction text files (not JSON)
    write_mcfunction(
        os.path.join(OUT, "data", "magic", "function", "debug", "on.mcfunction"),
        [
            "scoreboard objectives add magic_debug dummy",
            "scoreboard players set @s magic_debug 1",
        ],
    )
    write_mcfunction(
        os.path.join(OUT, "data", "magic", "function", "debug", "off.mcfunction"),
        ["scoreboard players set @s magic_debug 0"],
    )
    write_mcfunction(
        os.path.join(OUT, "data", "magic", "function", "debug", "give.mcfunction"),
        [
            "loot give @s loot magic:debug/essence",
            "give @s minecraft:book 1",
        ],
    )
    # testing aid: everything the secret bread recipe needs
    write_mcfunction(
        os.path.join(OUT, "data", "magic", "function", "debug", "secret_bread.mcfunction"),
        [
            "loot give @s loot magic:debug/essence",
            "give @s minecraft:golden_apple 1",
            "give @s minecraft:golden_carrot 1",
            "give @s minecraft:cooked_beef 1",
            "give @s minecraft:cooked_mutton 1",
            "give @s minecraft:cooked_porkchop 1",
            "give @s minecraft:cod 1",
            "give @s minecraft:bread 1",
            "give @s minecraft:suspicious_stew 1",
        ],
    )
    write_json(
        os.path.join(OUT, "data", "magic", "loot_table", "debug", "essence.json"),
        {
            "type": "minecraft:chest",
            "pools": [
                {
                    "rolls": 1,
                    "entries": [
                        {
                            "type": "minecraft:item",
                            "name": ESSENCE_BASE,
                            "modifier": [
                                {"type": "minecraft:set_count", "count": 9},
                                {"type": "minecraft:set_components", "components": ESSENCE},
                            ],
                        }
                    ],
                }
            ],
        },
    )


def make_zip():
    if os.path.exists(ZIP):
        os.remove(ZIP)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(OUT):
            for name in files:
                full = os.path.join(base, name)
                z.write(full, os.path.relpath(full, OUT))


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    n, b = build_loot_tables()
    build_static()
    make_zip()
    print(f"built: {n} hostile tables, {b} boss tables -> {OUT}")
    print("zip:", ZIP, os.path.getsize(ZIP), "bytes")


if __name__ == "__main__":
    main()
