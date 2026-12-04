"""Patches main.py for the map system (farm, town, houses). Run it once from the project folder:

    python tools/patch_main.py

Every change is checked first. If one of them does not match your main.py, nothing is written and the
script tells you which one, so main.py is never left half changed.
"""

FILE = "main.py"

# (what to find, what to put instead); each "find" must exist exactly once in main.py
CHANGES = [
    (
        "    global profile, world, player, camera, game_time,",
        "    global maps, current_map\n    global profile, world, player, camera, game_time,",
    ),
    (
        "    world = TileMap(config.MAP_FILE, config.TILES_FILE, config.BUILDINGS_FILE)\n",
        "    maps = Maps(config.MAPS_FILE)\n    current_map = maps.start\n    world = maps.get(current_map)\n",
    ),
    (
        "    world.story = story ",
        "    maps.story = story\n    world.story = story ",
    ),
    (
        "        affection.load(profile[\"save\"].get(\"affection\"))\n",
        "        affection.load(profile[\"save\"].get(\"affection\"))\n"
        "        saved_map = profile[\"save\"].get(\"map\", \"farm\")\n"
        "        if saved_map in maps.info:\n"
        "            go_to_map(saved_map)           # a game saved in town continues in town\n",
    ),
    (
        "def save_game():",
        "def on_farm():\n"
        "    \"\"\"Return True while the player is on the farm map (soil, crops, hives, cows and villagers live there).\"\"\"\n"
        "    return current_map == \"farm\"\n"
        "\n\n"
        "def go_to_map(name, tile=None):\n"
        "    \"\"\"Move the player to another map. tile is where the player appears; without it the position stays.\"\"\"\n"
        "    global world, current_map\n"
        "    current_map = name\n"
        "    world = maps.get(name)\n"
        "    camera.set_bounds(world.pixel_size, config.CAMERA_PADDING)\n"
        "    if tile is not None:\n"
        "        size = config.TILE_SIZE\n"
        "        player.pos = pygame.Vector2(tile[0] * size + (size - player.width) // 2,\n"
        "                                    tile[1] * size + (size - player.height) // 2)\n"
        "\n\n"
        "def save_game():",
    ),
    (
        "    return write_save(data, profile[\"slot\"])",
        "    data[\"map\"] = current_map\n    return write_save(data, profile[\"slot\"])",
    ),
    (
        "    player.respawn_home()",
        "    go_to_map(\"farm\")                   # you always wake up at home, even after passing out in town\n    player.respawn_home()",
    ),
    (
        "    npc_found = None\n"
        "    for npc in npcs:\n"
        "        if npc.tile == (tx, ty):\n"
        "            npc_found = npc\n"
        "\n"
        "    cow_found = None\n"
        "    for cow in cows:\n"
        "        if cow.is_on_tile(tx, ty):\n"
        "            cow_found = cow\n",
        "    npc_found = None\n"
        "    cow_found = None\n"
        "    if on_farm():                      # villagers, cows and pickups only exist on the farm map for now\n"
        "        for npc in npcs:\n"
        "            if npc.tile == (tx, ty):\n"
        "                npc_found = npc\n"
        "        for cow in cows:\n"
        "            if cow.is_on_tile(tx, ty):\n"
        "                cow_found = cow\n",
    ),
    (
        "    elif pickups.at(tx, ty, story, quests) is not None:",
        "    elif on_farm() and pickups.at(tx, ty, story, quests) is not None:",
    ),
    (
        "            start_new_day(slept=True)\n    else:\n        taken =",
        "            start_new_day(slept=True)\n    elif on_farm():\n        taken =",
    ),
    (
        "    best, best_score = None, None\n    for npc in npcs:",
        "    best, best_score = None, None\n    for npc in (npcs if on_farm() else []):",
    ),
    (
        "        if game_time.update(dt):\n"
        "            start_new_day(slept=False)\n"
        "\n"
        "        for npc in npcs:\n"
        "            npc.update(dt, game_time.minutes, world)\n"
        "\n"
        "        # a villager who has a quest for the player walks over and talks\n"
        "        visits.update(dt, quests, npcs, player, world, inventory, story,\n"
        "                      lambda name, lines: dialogue_box.open(name, personalize(lines, profile[\"name\"])),\n"
        "                      lambda text: hud.show_notice(text, 3, config.BAD))\n"
        "\n"
        "        blocked = set(farm.soil) | {npc.tile for npc in npcs} | {player.get_tile()}\n"
        "        for cow in cows:\n"
        "            cow.update(dt, world, blocked, player.get_rect(), cows)\n"
        "        world.moving_obstacles = [cow.get_hitbox() for cow in cows]\n",
        "        # stepping on a warp tile (a map exit or a house door mat) takes the player to another map\n"
        "        warp = maps.find_warp(current_map, player.get_tile())\n"
        "        if warp is not None:\n"
        "            go_to_map(warp[\"to\"], warp[\"arrive\"])\n"
        "\n"
        "        if game_time.update(dt):\n"
        "            start_new_day(slept=False)\n"
        "\n"
        "        farm_world = maps.get(\"farm\")          # villagers and cows keep living on the farm map\n"
        "        for npc in npcs:\n"
        "            npc.update(dt, game_time.minutes, farm_world)\n"
        "\n"
        "        # a villager who has a quest for the player walks over and talks\n"
        "        if on_farm():\n"
        "            visits.update(dt, quests, npcs, player, world, inventory, story,\n"
        "                          lambda name, lines: dialogue_box.open(name, personalize(lines, profile[\"name\"])),\n"
        "                          lambda text: hud.show_notice(text, 3, config.BAD))\n"
        "\n"
        "        blocked = set(farm.soil) | {npc.tile for npc in npcs} | {player.get_tile()}\n"
        "        for cow in cows:\n"
        "            cow.update(dt, farm_world, blocked, player.get_rect(), cows)\n"
        "        farm_world.moving_obstacles = [cow.get_hitbox() for cow in cows]\n",
    ),
    (
        "    farm.draw(screen, camera)\n"
        "    pickups.draw(screen, camera, story, quests)\n"
        "    apiary.draw(screen, camera)\n",
        "    if on_farm():\n"
        "        farm.draw(screen, camera)\n"
        "        pickups.draw(screen, camera, story, quests)\n"
        "        apiary.draw(screen, camera)\n",
    ),
    (
        "    for walker in npcs + cows:",
        "    for walker in (npcs + cows if on_farm() else []):",
    ),
]


def main():
    """Apply every change to main.py, or none of them."""
    with open(FILE) as f:
        text = f.read()

    if "current_map" in text:
        print("main.py already has the map system. Nothing to do.")
        return

    # the import: use the Maps import that is already there, or replace the TileMap one
    if "from world.maps import Maps" in text:
        text = text.replace("from world.tilemap import TileMap\n", "")
    else:
        text = text.replace("from world.tilemap import TileMap\n", "from world.maps import Maps\n")

    problems = []
    for number, (old, new) in enumerate(CHANGES, start=1):
        found = text.count(old)
        if found != 1:
            problems.append("change " + str(number) + " matched " + str(found) + " times: " + old.strip()[:60])
        else:
            text = text.replace(old, new)

    if problems:
        print("main.py was NOT changed. These did not match:")
        for problem in problems:
            print("  -", problem)
        return

    with open(FILE, "w") as f:
        f.write(text)
    print("main.py patched:", len(CHANGES), "changes applied.")


main()