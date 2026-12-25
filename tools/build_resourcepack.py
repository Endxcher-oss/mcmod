#!/usr/bin/env python3
"""Build the tiny client resource pack that makes the essence base item look and
read as 魔法原质 everywhere (JEI, vanilla recipe book, creative inventory).

Recipe ingredients are stored as plain item ids (Ingredient.CODEC = HolderSet<Item>),
so the pack renames / re-models the base item `minecraft:command_block_minecart`
on the client. Install the zip as <world>/resources.zip so it loads automatically.
"""
import json
import os
import shutil
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "magic-resourcepack")
ZIP = os.path.join(ROOT, "magic-resourcepack.zip")

BASE = "minecraft:command_block_minecart"


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)

    write(os.path.join(OUT, "pack.mcmeta"),
          {"pack": {"description": "魔法原质外观", "min_format": [97, 1], "max_format": [97, 1]}})
    write(os.path.join(OUT, "assets", "minecraft", "items", "command_block_minecart.json"),
          {"model": {"type": "minecraft:model", "model": "minecraft:item/amethyst_shard"}})
    write(os.path.join(OUT, "assets", "minecraft", "lang", "zh_cn.json"),
          {"item.minecraft.command_block_minecart": "魔法原质"})
    write(os.path.join(OUT, "assets", "minecraft", "lang", "en_us.json"),
          {"item.minecraft.command_block_minecart": "Magic Essence"})

    if os.path.exists(ZIP):
        os.remove(ZIP)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(OUT):
            for name in files:
                full = os.path.join(base, name)
                z.write(full, os.path.relpath(full, OUT))
    print("built:", OUT, "->", ZIP, os.path.getsize(ZIP), "bytes")


if __name__ == "__main__":
    main()
