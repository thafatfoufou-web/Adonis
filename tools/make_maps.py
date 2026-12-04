"""Builds maps/town.txt and maps/house.txt, and cuts the road out of the farm.

Run it from the project folder:   python tools/make_maps.py
Change a number or a tile id below, run it again, and the map files are rewritten.
Tile ids come from data/tiles.json.
"""

import os

# ---------- tile ids ----------
GRASS = "1"
ROAD = "5"
BUSH = "7"
BUSH_2 = "9"
SELLING_BOX = "4"
HEDGE = "40"
HEDGE_2 = "41"
RED_FLOWER = "50"           # hino, the red wildflower
YELLOW_FLOWER = "51"        # daffodil, the yellow wildflower
COBBLE = "60"
BARREL = "61"
CHEST = "62"
SACK = "63"
LANTERN = "64"
SIGN = "65"
SIGN_ARROW = "66"
POT = "67"
HOUSE_WALL = "70"
HOUSE_FLOOR = "71"
DOOR_MAT = "72"

# border walls: top-left, top, top-right, left, right, bottom-left, bottom, bottom-right
BORDER = ["30", "31", "32", "33", "34", "35", "36", "37"]

# ---------- the town ----------
TOWN_FILE = "maps/town.txt"
TOWN_WIDTH = 44
TOWN_HEIGHT = 34
HOUSE_X = [3, 12, 26, 35]             # left tile of each house (they are 6 tiles wide); the doors are at x+2 and x+3
HOUSE_Y = 2
SQUARE = (10, 12, 33, 26)             # the cobble plaza: first column, first row, last column, last row
ROAD_COLUMNS = (21, 22)               # the road from the farm: it comes into the town from the top

# ---------- the house inside ----------
HOUSE_FILE = "maps/house.txt"
HOUSE_WIDTH = 14
HOUSE_HEIGHT = 10
HOUSE_DOOR_COLUMNS = (6, 7)

# ---------- the farm exit ----------
FARM_FILE = "maps/farm_big.txt"
FARM_EXIT_COLUMN = 28
FARM_EXIT_ROWS = range(41, 46)


def check_map(path):
    """Read a map file back and report if its rows do not all have the same length."""
    with open(path) as f:
        rows = [line.split() for line in f if line.strip()]
    widths = sorted(set(len(row) for row in rows))
    if len(widths) == 1:
        print("ok:", path, str(widths[0]) + "x" + str(len(rows)))
    else:
        print("PROBLEM:", path, "has rows of different lengths:", widths)


def make_grid(width, height, tile):
    """Return a grid (a list of rows) filled with one tile id."""
    grid = []
    for y in range(height):
        row = []
        for x in range(width):
            row.append(tile)
        grid.append(row)
    return grid


def fill(grid, tile, first_x, first_y, last_x, last_y):
    """Fill a rectangle of tiles, both corners included."""
    for y in range(first_y, last_y + 1):
        for x in range(first_x, last_x + 1):
            grid[y][x] = tile


def put(grid, tile, x, y):
    """Put one tile at (x, y)."""
    grid[y][x] = tile


def write_map(path, grid):
    """Write the grid as a map file: one line per row, tile ids separated by spaces."""
    folder = os.path.dirname(path)
    if folder != "":
        os.makedirs(folder, exist_ok=True)
    lines = []
    for row in grid:
        lines.append(" ".join(row))
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("written:", path, str(len(grid[0])) + "x" + str(len(grid)))


def add_border(grid):
    """Put the wall ring around the whole map."""
    width = len(grid[0])
    height = len(grid)
    top_left, top, top_right, left, right, bottom_left, bottom, bottom_right = BORDER
    fill(grid, top, 0, 0, width - 1, 0)
    fill(grid, bottom, 0, height - 1, width - 1, height - 1)
    fill(grid, left, 0, 0, 0, height - 1)
    fill(grid, right, width - 1, 0, width - 1, height - 1)
    put(grid, top_left, 0, 0)
    put(grid, top_right, width - 1, 0)
    put(grid, bottom_left, 0, height - 1)
    put(grid, bottom_right, width - 1, height - 1)


def hedge_tile(x, y):
    """Return the hedge picture for a tile; the two pictures alternate like a checkerboard."""
    if (x + y) % 2 == 0:
        return HEDGE
    return HEDGE_2


def add_hedges(grid):
    """Put the hedge band inside the wall: two rows on top and bottom, one column on each side."""
    width = len(grid[0])
    height = len(grid)
    for x in range(1, width - 1):
        for y in (1, 2, height - 3, height - 2):
            put(grid, hedge_tile(x, y), x, y)
    for y in range(1, height - 1):
        put(grid, hedge_tile(1, y), 1, y)
        put(grid, hedge_tile(width - 2, y), width - 2, y)


def add_paths(grid):
    """Draw the plaza, the path along the house doors, the short path to each door and the road in from the farm."""
    first_x, first_y, last_x, last_y = SQUARE
    fill(grid, COBBLE, first_x, first_y, last_x, last_y)

    path_y = HOUSE_Y + 9                             # the row just under the door mats
    path_start = HOUSE_X[0] + 2
    path_end = HOUSE_X[-1] + 3
    fill(grid, COBBLE, path_start, path_y, path_end, path_y)

    for house_x in HOUSE_X:                          # the door mats are on the row above the path
        fill(grid, COBBLE, house_x + 2, path_y - 1, house_x + 3, path_y)

    fill(grid, ROAD, ROAD_COLUMNS[0], 0, ROAD_COLUMNS[1], path_y - 1)   # the road from the farm, through the top wall


def add_flowers(grid):
    """Put a row of red and yellow wildflowers along the top and the bottom edge of the plaza."""
    first_x, first_y, last_x, last_y = SQUARE
    top_row = first_y + 1
    bottom_row = last_y - 1
    for x in range(first_x + 1, last_x, 2):
        if (x // 2) % 2 == 0:
            put(grid, RED_FLOWER, x, top_row)
            put(grid, YELLOW_FLOWER, x, bottom_row)
        else:
            put(grid, YELLOW_FLOWER, x, top_row)
            put(grid, RED_FLOWER, x, bottom_row)


def add_props(grid):
    """Put the barrels, sacks, pots, chests, lanterns, signs, the selling box and the bushes."""
    first_x, first_y, last_x, last_y = SQUARE

    put(grid, BARREL, first_x, 16)
    put(grid, BARREL, last_x, 16)
    put(grid, SACK, first_x, 17)
    put(grid, SACK, last_x, 17)
    put(grid, POT, first_x, 23)
    put(grid, POT, last_x, 23)
    put(grid, CHEST, first_x, 24)
    put(grid, CHEST, last_x, 24)

    for x, y in ((first_x, first_y), (last_x, first_y), (first_x, last_y), (last_x, last_y)):
        put(grid, LANTERN, x, y)

    put(grid, SIGN, ROAD_COLUMNS[0] - 1, 4)
    put(grid, SIGN_ARROW, ROAD_COLUMNS[1] + 1, 4)

    put(grid, SELLING_BOX, first_x + 2, last_y - 1)

    bushes = [(4, 29), (5, 29), (4, 30), (38, 29), (39, 29), (39, 30), (7, 28), (35, 28)]
    for x, y in bushes:
        if (x + y) % 2 == 0:
            put(grid, BUSH, x, y)
        else:
            put(grid, BUSH_2, x, y)


def make_town():
    """Build the town map and write it."""
    grid = make_grid(TOWN_WIDTH, TOWN_HEIGHT, GRASS)
    add_border(grid)
    add_hedges(grid)
    add_paths(grid)
    add_flowers(grid)
    add_props(grid)
    write_map(TOWN_FILE, grid)


def make_house():
    """Build the empty room (the furniture is in data/buildings_house.json) and write it."""
    grid = make_grid(HOUSE_WIDTH, HOUSE_HEIGHT, HOUSE_FLOOR)
    fill(grid, HOUSE_WALL, 0, 0, HOUSE_WIDTH - 1, 1)                          # the back wall is two rows tall
    fill(grid, HOUSE_WALL, 0, 0, 0, HOUSE_HEIGHT - 1)
    fill(grid, HOUSE_WALL, HOUSE_WIDTH - 1, 0, HOUSE_WIDTH - 1, HOUSE_HEIGHT - 1)
    fill(grid, HOUSE_WALL, 0, HOUSE_HEIGHT - 1, HOUSE_WIDTH - 1, HOUSE_HEIGHT - 1)
    fill(grid, DOOR_MAT, HOUSE_DOOR_COLUMNS[0], HOUSE_HEIGHT - 1, HOUSE_DOOR_COLUMNS[1], HOUSE_HEIGHT - 1)
    write_map(HOUSE_FILE, grid)


def cut_farm_exit():
    """Turn one column of the farm's bottom edge into a road (safe to run twice)."""
    with open(FARM_FILE) as f:
        grid = []
        for line in f:
            if line.strip():
                grid.append(line.split())
    for y in FARM_EXIT_ROWS:
        put(grid, ROAD, FARM_EXIT_COLUMN, y)
    write_map(FARM_FILE, grid)


make_town()
make_house()
cut_farm_exit()

check_map(TOWN_FILE)
check_map(HOUSE_FILE)
check_map(FARM_FILE)