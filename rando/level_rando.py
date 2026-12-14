import os
import byml
import random
import zstandard
from info import ENEMY_LIST, TALKING_FLOWER_NAMES

def randomize_level_content(print, randomize_enemies, randomize_wonder_effects, randomize_ko, randomize_wiggler, randomize_timer, randomize_flowers):
    strs = []

    if not randomize_enemies and not randomize_wonder_effects and not randomize_flowers: return

    if randomize_enemies: strs.append("Enemies")
    if randomize_ko: strs.append("KO Arena Enemies")
    if randomize_wiggler: strs.append("Wiggler Enemies")
    if randomize_wonder_effects: strs.append("Wonder Effects")
    if randomize_timer: strs.append("Wonder Effect Timers")
    if randomize_flowers: strs.append("Talking Flowers")

    print(f"Randomizing level content with {', '.join(strs)}...")

    print("Decompiling BYML...")
    arr = os.listdir("levels")
    levels = {}

    for fpath in arr:
        f = open(f'levels/{fpath}', "rb").read()
        decompressed = zstandard.decompress(f)
        file = byml.Byml(decompressed)
        document = file.parse()

        levels[fpath] = document

    wonder_types = [1, 3, 4, 5, 6, 7, 8, 9, 11]
    min_wonder_time = 60
    max_wonder_time = 120

    flower_lines = set()
    for level in levels.values():
        for actor in level.get("Actors", []):
            if actor["Gyaml"] in TALKING_FLOWER_NAMES:
                for key in ("MessageList", "SubMessageList"):
                    line = actor.get("Dynamic", {}).get(key)
                    if line:
                        flower_lines.add(line)
    flower_lines = sorted(flower_lines)

    print("Assigning new values...")
    for levelname in levels:
        level = levels[levelname]
        if "Actors" in level:
            for actor in level["Actors"]:
                if randomize_enemies:
                    if actor["Gyaml"].startswith("Enemy") and "Hanachan" not in actor["Gyaml"]:
                        actor["Gyaml"] = random.choice(ENEMY_LIST).replace("\n", "")
                if randomize_wonder_effects:
                    if actor["Gyaml"] == "ObjectWonderTag":
                        if randomize_timer:
                            time = random.randrange(min_wonder_time, max_wonder_time)
                            actor["Dynamic"]["WonderTime"] = byml.Float(time)
                        effect = random.choice(wonder_types)
                        actor["Dynamic"]["PlayerWonderType"] = byml.Int(effect)
                if randomize_flowers and actor["Gyaml"] in TALKING_FLOWER_NAMES:
                    for key in ("MessageList", "SubMessageList"):
                        if actor.get("Dynamic", {}).get(key):
                            actor["Dynamic"][key] = random.choice(flower_lines)

    if not os.path.exists("randomized/romfs/BancMapUnit/"):
        os.makedirs("randomized/romfs/BancMapUnit/")

    print("Compiling BYML...")
    byml_levels = {}
    for levelname in levels:
        level = levels[levelname]
        writer = byml.Writer(level, be=False, version=7)
        b = writer.get_bytes()

        compressed = zstandard.compress(b)


        fpath = f"randomized/romfs/BancMapUnit/{levelname}"
        with open(fpath, "+wb") as f:
            f.write(compressed)

    print("Randomized level content!")