"""Several maps (farm, town, houses...) and the warps that connect them. Everything is listed in data/maps.json."""

import json
import config
from world.tilemap import TileMap


class Maps:
    """Loads the maps of the game one by one and knows which tiles lead to another map."""

    def __init__(self, path):
        """Read maps.json: the start map, the list of maps and the list of warps."""
        with open(path) as f:
            data = json.load(f)

        self.start = data["start"]
        self.info = data["maps"]
        self.story = None            # set by main.py; buildings that need a story flag read it
        self.loaded = {}             # map name -> TileMap, filled the first time a map is needed

        self.warps = {}              # (map name, tile) -> warp entry
        for warp in data["warps"]:
            for tile in warp["tiles"]:
                self.warps[(warp["map"], tuple(tile))] = warp

    def get(self, name):
        """Return the TileMap of a map, loading it the first time."""
        if name not in self.loaded:
            entry = self.info[name]
            world = TileMap(entry["file"], config.TILES_FILE, entry.get("buildings"))
            world.farming = entry.get("farming", False)
            world.story = self.story
            self.loaded[name] = world
        return self.loaded[name]

    def find_warp(self, map_name, tile):
        """Return the warp on this tile of this map, or None."""
        return self.warps.get((map_name, tile))