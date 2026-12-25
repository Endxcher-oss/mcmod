#!/usr/bin/env python3
"""Fetch the official 26.3 server jar and extract the vanilla data we build on.

Creates .work/server.jar and .work/data/{loot_table,recipe,tags}.
Safe to re-run; skips the download if .work/server.jar already exists.
"""
import io
import json
import os
import re
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, ".work")
MANIFEST = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
VERSION = "26.3"

PREFIXES = (
    "data/minecraft/loot_table/",
    "data/minecraft/recipe/",
    "data/minecraft/tags/entity_type/",
)


def download(url, path):
    print("downloading", url)
    with urllib.request.urlopen(url, timeout=300) as r, open(path, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)


def get_server_url():
    with urllib.request.urlopen(MANIFEST, timeout=60) as r:
        manifest = json.load(r)
    url = next(v["url"] for v in manifest["versions"] if v["id"] == VERSION)
    with urllib.request.urlopen(url, timeout=60) as r:
        meta = json.load(r)
    return meta["downloads"]["server"]["url"]


def main():
    os.makedirs(WORK, exist_ok=True)
    jar = os.path.join(WORK, "server.jar")
    if not os.path.exists(jar):
        download(get_server_url(), jar)

    outer = zipfile.ZipFile(jar)
    inner_name = next(
        n for n in outer.namelist() if re.search(r"versions/.*/server-.*\.jar$", n)
    )
    inner = zipfile.ZipFile(io.BytesIO(outer.read(inner_name)))

    base = os.path.join(WORK, "data")
    count = 0
    for name in inner.namelist():
        if name.endswith("/") or not name.startswith(PREFIXES):
            continue
        path = os.path.join(base, name[len("data/minecraft/"):])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(inner.read(name))
        count += 1
    print("extracted", count, "files to", base)


if __name__ == "__main__":
    main()
