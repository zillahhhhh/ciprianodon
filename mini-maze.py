import pygame
import sys
import os
import math
import random

pygame.init()
pygame.mixer.init()

# ══════════════════════════════════════════════════════════════════════════════
# CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════
WIDTH, HEIGHT = 1024, 768
TILE  = 26
FPS   = 60

BLACK        = (  0,   0,   0)
WHITE        = (255, 255, 255)
BG_DEEP      = (  8,   5,   3)
BG_PANEL     = ( 22,  16,  10)
BG_ROW_ALT   = ( 32,  24,  14)
AMBER        = (200, 140,  30)
AMBER_DK     = ( 80,  50,   8)
AMBER_BRT    = (255, 195,  70)
MOSS         = ( 60, 110,  55)
MOSS_DK      = ( 22,  45,  18)
BONE         = (210, 195, 165)
BLOOD        = (160,  35,  30)
BLOOD_DK     = ( 60,  10,   8)
IRON         = (130, 120, 108)
IRON_DK      = ( 50,  45,  38)
FIRE         = (220, 100,  25)
WALL_FACE    = ( 48,  36,  22)
WALL_MORTAR  = ( 20,  14,   8)
WALL_LIGHT   = ( 75,  58,  35)
WALL_DARK    = ( 28,  20,  10)
WALL_CAP     = ( 92,  72,  42)
FLOOR_BASE   = (  6,   4,   2)
FLOOR_LINE   = ( 16,  11,   6)
FLOOR_STONE  = ( 12,   8,   4)
HUD_BG       = ( 10,   7,   3)
HUD_LINE     = ( 55,  38,  18)
MAGNET_COL   = (255, 190,  40)
CLOAK_COL    = ( 70, 200, 160)
DOT_COL      = (180, 165, 130)
PELLET_COL   = (230, 160,  30)
CYAN         = ( 50, 220, 220)
PURPLE       = (180,  80, 220)

# Wire puzzle colours
WIRE_BG      = ( 15,  10,   5)
WIRE_CELL_BG = ( 28,  20,  10)
WIRE_CELL_BD = ( 55,  40,  18)
WIRE_LIT     = (255, 210,  60)
WIRE_DIM     = ( 80,  60,  20)
WIRE_SOURCE  = (255, 140,  20)
WIRE_TARGET  = (220, 255,  80)
WIRE_FREEZE  = ( 80, 200, 255)
WIRE_BRT     = (255, 240, 160)

# Lock puzzle colours
LOCK_BG      = (  8,   5,  18)
LOCK_CELL_BG = ( 22,  14,  38)
LOCK_CELL_BD = ( 80,  40, 120)
LOCK_LIT     = (200, 120, 255)
LOCK_DIM     = ( 60,  30,  90)
LOCK_CORRECT = ( 80, 255, 160)
LOCK_WRONG   = (255,  80,  80)
LOCK_DIAL_BG = ( 35,  20,  55)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mini Maze: Initial Power")
clock  = pygame.time.Clock()

# ══════════════════════════════════════════════════════════════════════════════
# FONTS
# ══════════════════════════════════════════════════════════════════════════════
_POPPINS = {
    "bold":    "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
    "medium":  "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf",
    "regular": "/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf",
}

def load_font(size, weight="bold"):
    path = _POPPINS.get(weight, _POPPINS["bold"])
    if os.path.exists(path):
        return pygame.font.Font(path, size)
    for name in ["dejavusans", "freesans", "liberationsans"]:
        try:
            return pygame.font.SysFont(name, size, bold=(weight == "bold"))
        except Exception:
            pass
    return pygame.font.SysFont(None, size)

FONT_TITLE   = load_font(52, "bold")
FONT_LARGE   = load_font(30, "bold")
FONT_MED     = load_font(20, "medium")
FONT_SMALL   = load_font(16, "regular")
FONT_HUD     = load_font(17, "bold")
FONT_TINY    = load_font(12, "regular")
FONT_POWER   = load_font(26, "bold")

# ══════════════════════════════════════════════════════════════════════════════
# ASSETS
# ══════════════════════════════════════════════════════════════════════════════
ASSET_DIR = os.path.dirname(os.path.abspath(__file__))

def load_image(name):
    path = os.path.join(ASSET_DIR, name)
    if os.path.exists(path):
        return pygame.image.load(path).convert_alpha()
    return None

sprite_sheet_raw = load_image("characgirl.png")
bg_image_raw     = load_image("bg.png")

music_path = os.path.join(ASSET_DIR, "mm.mp3")
if os.path.exists(music_path):
    try:
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.set_volume(0.40)
        pygame.mixer.music.play(-1)
    except Exception:
        pass

# ══════════════════════════════════════════════════════════════════════════════
# SPRITE EXTRACTION
# ══════════════════════════════════════════════════════════════════════════════
SPRITE_FRAME_W = 64
SPRITE_FRAME_H = 64
SPRITE_SCALE   = 0.72
ANIM_SPEED     = 10

def _extract_frame(sheet, row, col):
    if sheet is None:
        return None
    sw, sh = sheet.get_size()
    x, y = col * SPRITE_FRAME_W, row * SPRITE_FRAME_H
    if x + SPRITE_FRAME_W > sw or y + SPRITE_FRAME_H > sh:
        return None
    ow = max(1, int(SPRITE_FRAME_W * SPRITE_SCALE))
    oh = max(1, int(SPRITE_FRAME_H * SPRITE_SCALE))
    surf = pygame.Surface((SPRITE_FRAME_W, SPRITE_FRAME_H), pygame.SRCALPHA)
    surf.blit(sheet, (0, 0), (x, y, SPRITE_FRAME_W, SPRITE_FRAME_H))
    return pygame.transform.smoothscale(surf, (ow, oh))

def _extract_walk(sheet, row):
    frames = []
    for col in [1, 2]:
        f = _extract_frame(sheet, row, col)
        if f:
            frames.append(f)
    if not frames:
        f0 = _extract_frame(sheet, row, 0)
        if f0:
            frames = [f0]
    return frames

_DIR_ROWS = {"down": 10, "up": 8, "left": 9, "right": 11}
player_sprites = {d: _extract_walk(sprite_sheet_raw, r) for d, r in _DIR_ROWS.items()}

if not player_sprites["right"] and player_sprites["left"]:
    player_sprites["right"] = [pygame.transform.flip(f, True, False)
                                for f in player_sprites["left"]]

IDLE_FRONT = _extract_frame(sprite_sheet_raw, 10, 0)
if IDLE_FRONT is None:
    IDLE_FRONT = _extract_frame(sprite_sheet_raw, 2, 0)

PLAYER_SIZE = int(SPRITE_FRAME_W * SPRITE_SCALE)

def get_player_frame(direction, anim_tick, idle=False):
    if idle:
        return IDLE_FRONT
    frames = player_sprites.get(direction, [])
    if not frames:
        return IDLE_FRONT
    return frames[(anim_tick // ANIM_SPEED) % len(frames)]


# ══════════════════════════════════════════════════════════════════════════════
# MAZE LEVELS
# ══════════════════════════════════════════════════════════════════════════════

# LEVEL 1 — original dungeon with MORE pellets (P)
_RAW_LEVEL1 = [
    "####################################",
    "#S..................................P#",
    "#.####.######.######.######.#####.##",
    "#.#..#....#.......#.......#....#...#",
    "#.#.##.##.#.#####.#.#####.#.##.##.##",
    "#.#....##...#...#...#...#...##....#",
    "#.######.####.#.#.#.#.#.####.######",
    "#........#.P..#...#...#....#.......#",
    "#.######.#.##.#####.#.##.#.#.#####.#",
    "#.#....#...#.......#.......#...#...#",
    "#P#.##.#.###.#####.#.#####.###.##.P#",
    "#...##.#...#.#...#...#...#...#.##..#",
    "#.####.###.#.#.#.#####.#.#.###.####",
    "#.#....#...#...#.......#...#...#...#",
    "#.#.##.#.#######E########.#.##.#.##",
    "#...##...#.....#.#.....#...##...P..#",
    "#.####.#.#.###.#.#.###.#.#.####.###",
    "#.#....#...#.....E.....#...#....#..#",
    "#.#.######.#.#######.#.######.#.##.#",
    "#...#....#...#.P...#...#....#...#..#",
    "#.###.##.###.#.###.#.###.##.###.###",
    "#.#...##...#...#.#...#...##...#....#",
    "#.#.####.###.###.###.###.####.#.##.#",
    "#E..#..#...#.#.....#.#...#..#...#.E#",
    "#.###.##.#.#.#.###.#.#.#.##.###.###",
    "#.#.....#.#...#...#...#.#.......#..#",
    "#P..........................E.......P#",
    "####################################",
]

# LEVEL 2 — deeper crypts, more complex layout, more pellets, faster enemies
_RAW_LEVEL2 = [
    "####################################",
    "#S......P...........................#",
    "#.##.######.######.######.######.###",
    "#..#......#...P..#.......#....#....#",
    "#.##.####.##.###.##.###.##.##.####.#",
    "#....#..P.....#.......#.....#......#",
    "#.####.######.##.###.##.######.####",
    "#..P...#....#..#.#.#..#....#...P...#",
    "#.####.#.##.##.#.#.##.##.#.#.####.#",
    "#....#...##..#...#...#..##...#.....#",
    "#.##.###.##.###.###.###.##.###.###.#",
    "#..#...#...P.#.....#.....#...#...#.#",
    "#.##.#.#.##.##.###.##.##.##.#.##.#.#",
    "#P...#...#....#E#...#E#....#...#...#",
    "#.####.###.##.#.#.#.#.#.##.###.####",
    "#.....#...P##...#.#...##P...#......#",
    "#.####.#.####.##.#.##.####.#.####.#",
    "#....#.#...#....#.#....#...#.#.....#",
    "#.##.##.##.##.###.###.##.##.##.##.##",
    "#..#....#.P.#...#...#...#.P.#....#.#",
    "#.##.##.#.###.#.#.#.#.#.###.#.##.#.#",
    "#....##.#...#.#...#...#.#...#.##...#",
    "#.####.###.##.###.###.##.###.###.###",
    "#P.......#....#.....#....#.......P.#",
    "#.######.##.#.#.###.#.#.##.######.#",
    "#.#....#.....#...#...#.....#....#..#",
    "#...E.....P..............E.....P...#",
    "####################################",
]

_TARGET_W = 36
_TARGET_H = 28

def _fix_level(raw):
    fixed = []
    for _row in (raw + ['#'*_TARGET_W]*_TARGET_H)[:_TARGET_H]:
        _r = _row[:_TARGET_W].ljust(_TARGET_W, '.')
        _r = '#' + _r[1:_TARGET_W-1] + '#'
        fixed.append(_r)
    fixed[0]  = '#' * _TARGET_W
    fixed[-1] = '#' * _TARGET_W
    return fixed

def _flood_fill_check(level):
    start_c, start_r = 1, 1
    for r, row in enumerate(level):
        for c, ch in enumerate(row):
            if ch == 'S':
                start_c, start_r = c, r
    visited = set()
    queue = [(start_c, start_r)]
    while queue:
        c, r = queue.pop()
        if (c, r) in visited: continue
        if r < 0 or r >= len(level) or c < 0 or c >= len(level[0]): continue
        if level[r][c] == '#': continue
        visited.add((c, r))
        for dc, dr in [(1,0),(-1,0),(0,1),(0,-1)]:
            queue.append((c+dc, r+dr))
    return visited

def _ensure_connected(level):
    rows = [list(r) for r in level]
    def reachable():
        return _flood_fill_check([''.join(r) for r in rows])
    reached = reachable()
    all_floor = {(c,r) for r,row in enumerate(rows)
                 for c,ch in enumerate(row)
                 if ch not in ('#',) and 1<=c<_TARGET_W-1 and 1<=r<_TARGET_H-1}
    unreached = all_floor - reached
    changed = True
    while unreached and changed:
        changed = False
        for (c, r) in list(unreached):
            for dc, dr in [(1,0),(-1,0),(0,1),(0,-1)]:
                nc, nr = c+dc, r+dr
                if (nc, nr) in reached and rows[nr][nc] != '#':
                    reached.add((c,r))
                    unreached.discard((c,r))
                    changed = True
                    break
                wc, wr = c+dc, r+dr
                nc2, nr2 = c+dc*2, r+dr*2
                if (1<=wc<_TARGET_W-1 and 1<=wr<_TARGET_H-1 and
                        rows[wr][wc] == '#' and (nc2,nr2) in reached):
                    rows[wr][wc] = '.'
                    reached.add((wc,wr))
                    reached.add((c,r))
                    unreached.discard((c,r))
                    changed = True
                    break
    return [''.join(r) for r in rows]

LEVEL_1 = _ensure_connected(_fix_level(_RAW_LEVEL1))
LEVEL_2 = _ensure_connected(_fix_level(_RAW_LEVEL2))

ROWS = len(LEVEL_1)
COLS = _TARGET_W
MAZE_PIXEL_W = COLS * TILE
MAZE_PIXEL_H = ROWS * TILE
HUD_HEIGHT   = 46
MAZE_OX = (WIDTH  - MAZE_PIXEL_W) // 2
MAZE_OY = HUD_HEIGHT + (HEIGHT - HUD_HEIGHT - MAZE_PIXEL_H) // 2

def tile_rect(col, row):
    return pygame.Rect(MAZE_OX + col * TILE, MAZE_OY + row * TILE, TILE, TILE)

def is_wall(grid, col, row):
    if row < 0 or row >= len(grid) or col < 0 or col >= len(grid[0]):
        return True
    return grid[row][col] == '#'

_NR = random.Random(1337)
_TILE_NOISE = {(c, r): _NR.randint(0, 5)
               for r in range(ROWS+2) for c in range(COLS+2)}
_CRACK_OFF  = {(c, r): (_NR.randint(-3, 3), _NR.randint(-3, 3))
               for r in range(ROWS+2) for c in range(COLS+2)}


# ══════════════════════════════════════════════════════════════════════════════
# WIRE PUZZLE (Level 1)
# ══════════════════════════════════════════════════════════════════════════════
def rotate_pipe(bits):
    n = (bits >> 3) & 1
    e = (bits >> 2) & 1
    s = (bits >> 1) & 1
    w = (bits >> 0) & 1
    return (w << 3) | (n << 2) | (e << 1) | s

def has_connection(bits, direction):
    return bool(bits & {'N':8,'E':4,'S':2,'W':1}[direction])

GRID_COLS = 5
GRID_ROWS = 4
CELL_SIZE  = 68
PUZZLE_PAD = 22
PUZZLE_W   = GRID_COLS * CELL_SIZE + PUZZLE_PAD * 2
PUZZLE_H   = GRID_ROWS * CELL_SIZE + PUZZLE_PAD * 2 + 60
PUZZLE_X   = WIDTH  // 2 - PUZZLE_W // 2
PUZZLE_Y   = HEIGHT // 2 - PUZZLE_H // 2

def _generate_wire_puzzle():
    rng = random.Random()
    solved = [[0]*GRID_COLS for _ in range(GRID_ROWS)]
    fixed  = [[False]*GRID_COLS for _ in range(GRID_ROWS)]

    path = []
    visited = set()
    def dfs(c, r):
        visited.add((c,r))
        path.append((c,r))
        if c == GRID_COLS-1 and r == GRID_ROWS-1:
            return True
        dirs = [('E',1,0),('S',0,1),('W',-1,0),('N',0,-1)]
        rng.shuffle(dirs)
        for d, dc, dr in dirs:
            nc, nr = c+dc, r+dr
            if 0<=nc<GRID_COLS and 0<=nr<GRID_ROWS and (nc,nr) not in visited:
                if dfs(nc, nr):
                    return True
        path.pop()
        visited.discard((c,r))
        return False
    dfs(0, 0)

    dir_bit = {'N':8,'E':4,'S':2,'W':1}
    for i, (c,r) in enumerate(path):
        bits = 0
        if i > 0:
            pc, pr = path[i-1]
            if   pc == c-1: bits |= dir_bit['W']
            elif pc == c+1: bits |= dir_bit['E']
            elif pr == r-1: bits |= dir_bit['N']
            elif pr == r+1: bits |= dir_bit['S']
        if i < len(path)-1:
            nc, nr = path[i+1]
            if   nc == c+1: bits |= dir_bit['E']
            elif nc == c-1: bits |= dir_bit['W']
            elif nr == r+1: bits |= dir_bit['S']
            elif nr == r-1: bits |= dir_bit['N']
        solved[r][c] = bits if bits else 0b0101

    all_types = [0b0101,0b1010,0b1100,0b0110,0b0011,0b1001,
                 0b1110,0b0111,0b1011,0b1101,0b1111]
    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            if solved[r][c] == 0:
                solved[r][c] = rng.choice(all_types)

    fixed[0][0] = True
    fixed[GRID_ROWS-1][GRID_COLS-1] = True

    current = [[solved[r][c] for c in range(GRID_COLS)] for r in range(GRID_ROWS)]
    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            if not fixed[r][c]:
                n_rot = rng.randint(1, 3)
                for _ in range(n_rot):
                    current[r][c] = rotate_pipe(current[r][c])

    return current, solved, fixed


def _check_connected(grid):
    visited = set()
    queue = [(0, 0)]
    dir_map = [('N',0,-1,8,2),('E',1,0,4,1),('S',0,1,2,8),('W',-1,0,1,4)]
    while queue:
        c, r = queue.pop()
        if (c,r) in visited: continue
        visited.add((c,r))
        bits = grid[r][c]
        for _, dc, dr, my_bit, nb_bit in dir_map:
            if bits & my_bit:
                nc, nr = c+dc, r+dr
                if 0<=nc<GRID_COLS and 0<=nr<GRID_ROWS and (nc,nr) not in visited:
                    if grid[nr][nc] & nb_bit:
                        queue.append((nc,nr))
    return (GRID_COLS-1, GRID_ROWS-1) in visited


def _get_lit_cells(grid):
    lit = set()
    queue = [(0, 0)]
    dir_map = [('N',0,-1,8,2),('E',1,0,4,1),('S',0,1,2,8),('W',-1,0,1,4)]
    while queue:
        c, r = queue.pop()
        if (c,r) in lit: continue
        lit.add((c,r))
        bits = grid[r][c]
        for _, dc, dr, my_bit, nb_bit in dir_map:
            if bits & my_bit:
                nc, nr = c+dc, r+dr
                if 0<=nc<GRID_COLS and 0<=nr<GRID_ROWS and (nc,nr) not in lit:
                    if grid[nr][nc] & nb_bit:
                        queue.append((nc,nr))
    return lit


def draw_pipe_cell(surface, cx, cy, bits, lit, is_source, is_target, cell_size):
    half = cell_size // 2
    pipe_w = max(6, cell_size // 7)

    col  = WIRE_LIT if lit else WIRE_DIM
    bg_c = (45, 32, 14) if lit else WIRE_CELL_BG

    pygame.draw.rect(surface, bg_c,
                     (cx - half, cy - half, cell_size, cell_size),
                     border_radius=6)
    pygame.draw.rect(surface, WIRE_CELL_BD,
                     (cx - half, cy - half, cell_size, cell_size), 1,
                     border_radius=6)

    segs = {
        'N': (cx, cy, cx, cy - half),
        'E': (cx, cy, cx + half, cy),
        'S': (cx, cy, cx, cy + half),
        'W': (cx, cy, cx - half, cy),
    }
    for d, (x1,y1,x2,y2) in segs.items():
        if has_connection(bits, d):
            if lit:
                gs = pygame.Surface((abs(x2-x1)+pipe_w*4+2,
                                     abs(y2-y1)+pipe_w*4+2), pygame.SRCALPHA)
                gx = min(x1,x2)-pipe_w*2; gy = min(y1,y2)-pipe_w*2
                pygame.draw.line(gs, (*WIRE_LIT, 35),
                                 (x1-gx,y1-gy),(x2-gx,y2-gy), pipe_w*4)
                surface.blit(gs, (gx, gy))
            pygame.draw.line(surface, col, (x1,y1),(x2,y2), pipe_w)
            if lit:
                pygame.draw.line(surface, WIRE_BRT if lit else col,
                                 (x1,y1),(x2,y2), max(2,pipe_w//3))

    pygame.draw.circle(surface, col, (cx, cy), max(4, pipe_w))
    if lit:
        pygame.draw.circle(surface, AMBER_BRT, (cx, cy), max(2, pipe_w//2))

    if is_source:
        pygame.draw.circle(surface, WIRE_SOURCE, (cx, cy), half - 4, 3)
        lbl = FONT_TINY.render("SRC", True, WIRE_SOURCE)
        surface.blit(lbl, lbl.get_rect(center=(cx, cy + half - 10)))
    if is_target:
        pygame.draw.circle(surface, WIRE_TARGET, (cx, cy), half - 4, 3)
        lbl = FONT_TINY.render("DST", True, WIRE_TARGET)
        surface.blit(lbl, lbl.get_rect(center=(cx, cy + half - 10)))


class WirePuzzle:
    def __init__(self):
        self.active  = False
        self.solved  = False
        self.grid, self._solution, self._fixed = _generate_wire_puzzle()
        self.lit     = _get_lit_cells(self.grid)
        self.flash   = 0
        self.tick    = 0

    def open(self):
        self.active  = False
        self.solved  = False
        self.flash   = 0
        self.grid, self._solution, self._fixed = _generate_wire_puzzle()
        self.lit     = _get_lit_cells(self.grid)
        self.active  = True

    def _cell_at(self, mx, my):
        ox = PUZZLE_X + PUZZLE_PAD
        oy = PUZZLE_Y + PUZZLE_PAD + 42
        c  = (mx - ox) // CELL_SIZE
        r  = (my - oy) // CELL_SIZE
        if 0 <= c < GRID_COLS and 0 <= r < GRID_ROWS:
            rx = ox + c * CELL_SIZE + CELL_SIZE // 2
            ry = oy + r * CELL_SIZE + CELL_SIZE // 2
            if abs(mx - rx) < CELL_SIZE//2 and abs(my - ry) < CELL_SIZE//2:
                return int(c), int(r)
        return None

    def handle_click(self, mx, my):
        if not self.active or self.solved:
            return
        cell = self._cell_at(mx, my)
        if cell:
            c, r = cell
            if not self._fixed[r][c]:
                self.grid[r][c] = rotate_pipe(self.grid[r][c])
                self.lit = _get_lit_cells(self.grid)
                if _check_connected(self.grid):
                    self.solved = True
                    self.flash  = 90

    def update(self):
        if not self.active:
            return
        self.tick += 1
        if self.flash > 0:
            self.flash -= 1

    def draw(self, surface):
        if not self.active:
            return

        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 185))
        surface.blit(ov, (0, 0))

        border_col = WIRE_TARGET if self.solved else MAGNET_COL
        p_surf = pygame.Surface((PUZZLE_W, PUZZLE_H), pygame.SRCALPHA)
        p_surf.fill((*WIRE_BG, 240))
        surface.blit(p_surf, (PUZZLE_X, PUZZLE_Y))
        pygame.draw.rect(surface, border_col,
                         (PUZZLE_X, PUZZLE_Y, PUZZLE_W, PUZZLE_H), 2,
                         border_radius=10)
        pygame.draw.rect(surface, AMBER_DK,
                         (PUZZLE_X+4, PUZZLE_Y+4, PUZZLE_W-8, PUZZLE_H-8), 1,
                         border_radius=8)

        hx = PUZZLE_X + PUZZLE_W // 2
        hy = PUZZLE_Y + 20

        draw_outlined_text(surface, "⚡  CONNECT  THE  WIRE  ⚡",
                           FONT_MED, MAGNET_COL, AMBER_DK, hx, hy,
                           outline=2, shadow=True)
        sub = FONT_TINY.render("Click cells to rotate  ·  Connect SRC → DST",
                               True, IRON)
        surface.blit(sub, sub.get_rect(center=(hx, hy + 18)))

        ox = PUZZLE_X + PUZZLE_PAD
        oy = PUZZLE_Y + PUZZLE_PAD + 42
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                cx      = ox + c * CELL_SIZE + CELL_SIZE // 2
                cy      = oy + r * CELL_SIZE + CELL_SIZE // 2
                lit_c   = (c, r) in self.lit
                is_src  = (c == 0 and r == 0)
                is_dst  = (c == GRID_COLS-1 and r == GRID_ROWS-1)

                if self.solved and self.flash > 0:
                    alpha = int(160 * abs(math.sin(self.flash * 0.18)))
                    gs = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                    gs.fill((*WIRE_LIT, max(0, alpha)))
                    surface.blit(gs, (cx - CELL_SIZE//2, cy - CELL_SIZE//2))

                draw_pipe_cell(surface, cx, cy, self.grid[r][c],
                               lit_c, is_src, is_dst, CELL_SIZE-4)

        foot_y = oy + GRID_ROWS * CELL_SIZE + 14

        if self.solved:
            draw_outlined_text(surface, "✓  CIRCUIT COMPLETE!  MAGNET ACTIVE",
                               FONT_MED, WIRE_TARGET, MOSS_DK, hx, foot_y, outline=2)
            dm = FONT_TINY.render("Press SPACE to continue", True, IRON)
            surface.blit(dm, dm.get_rect(center=(hx, foot_y + 20)))
        else:
            draw_outlined_text(surface, "Route the power from SRC to DST",
                               FONT_MED, AMBER, AMBER_DK, hx, foot_y, outline=2)


# ══════════════════════════════════════════════════════════════════════════════
# LOCK COMBINATION PUZZLE (Level 2)
# ══════════════════════════════════════════════════════════════════════════════
LOCK_DIALS    = 4
LOCK_SYMBOLS  = ["@", "#", "%", "&", "*", "?"]
LOCK_PW       = 480
LOCK_PH       = 340
LOCK_PX       = WIDTH  // 2 - LOCK_PW // 2
LOCK_PY       = HEIGHT // 2 - LOCK_PH // 2

class LockPuzzle:
    """4-dial combination lock — scroll each dial to match the secret code."""

    def __init__(self):
        self.active  = False
        self.solved  = False
        self.flash   = 0
        self.tick    = 0
        self._code   = []
        self._current = []
        self._selected = 0   # which dial is selected
        self._shake   = 0    # wrong-answer shake
        self._attempts = 0
        self._hint_revealed = False

    def _new_code(self):
        rng = random.Random()
        self._code    = [rng.randint(0, len(LOCK_SYMBOLS)-1) for _ in range(LOCK_DIALS)]
        # Scramble starting positions (not matching code)
        self._current = []
        for i in range(LOCK_DIALS):
            val = (self._code[i] + rng.randint(1, len(LOCK_SYMBOLS)-1)) % len(LOCK_SYMBOLS)
            self._current.append(val)
        self._selected  = 0
        self._shake     = 0
        self._attempts  = 0
        self._hint_revealed = False

    def open(self):
        self.active   = False
        self.solved   = False
        self.flash    = 0
        self._new_code()
        self.active   = True

    def handle_event(self, event):
        if not self.active or self.solved:
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                self._selected = (self._selected - 1) % LOCK_DIALS
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                self._selected = (self._selected + 1) % LOCK_DIALS
            elif event.key == pygame.K_UP or event.key == pygame.K_w:
                self._current[self._selected] = (self._current[self._selected] + 1) % len(LOCK_SYMBOLS)
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self._current[self._selected] = (self._current[self._selected] - 1) % len(LOCK_SYMBOLS)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self._check()
        if event.type == pygame.MOUSEBUTTONDOWN:
            self._handle_mouse(event.pos, event.button)

    def _handle_mouse(self, pos, button):
        mx, my = pos
        # Calculate dial positions
        dial_w = 80
        gap    = 20
        total  = LOCK_DIALS * dial_w + (LOCK_DIALS-1) * gap
        start_x = LOCK_PX + (LOCK_PW - total) // 2
        dy_center = LOCK_PY + 155

        for i in range(LOCK_DIALS):
            dx = start_x + i * (dial_w + gap) + dial_w // 2
            # Up arrow region
            if abs(mx - dx) < dial_w//2 and abs(my - (dy_center - 55)) < 18:
                self._selected = i
                if button == 1:
                    self._current[i] = (self._current[i] + 1) % len(LOCK_SYMBOLS)
            # Down arrow region
            if abs(mx - dx) < dial_w//2 and abs(my - (dy_center + 55)) < 18:
                self._selected = i
                if button == 1:
                    self._current[i] = (self._current[i] - 1) % len(LOCK_SYMBOLS)
            # Dial body click = select
            if abs(mx - dx) < dial_w//2 and abs(my - dy_center) < 40:
                self._selected = i

        # Submit button
        btn_rect = pygame.Rect(LOCK_PX + LOCK_PW//2 - 70, LOCK_PY + LOCK_PH - 58, 140, 36)
        if btn_rect.collidepoint(mx, my) and button == 1:
            self._check()

    def _check(self):
        self._attempts += 1
        if self._current == self._code:
            self.solved = True
            self.flash  = 90
        else:
            self._shake = 18
            if self._attempts >= 3:
                self._hint_revealed = True

    def update(self):
        if not self.active:
            return
        self.tick += 1
        if self.flash > 0:
            self.flash -= 1
        if self._shake > 0:
            self._shake -= 1

    def draw(self, surface):
        if not self.active:
            return

        # Dim overlay
        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 200))
        surface.blit(ov, (0, 0))

        # Panel shake
        sx = int(math.sin(self._shake * 1.4) * 4) if self._shake > 0 else 0
        px, py = LOCK_PX + sx, LOCK_PY

        border_col = LOCK_CORRECT if self.solved else LOCK_LIT

        p_surf = pygame.Surface((LOCK_PW, LOCK_PH), pygame.SRCALPHA)
        p_surf.fill((*LOCK_BG, 248))
        surface.blit(p_surf, (px, py))
        pygame.draw.rect(surface, border_col,
                         (px, py, LOCK_PW, LOCK_PH), 2, border_radius=12)
        pygame.draw.rect(surface, LOCK_CELL_BD,
                         (px+5, py+5, LOCK_PW-10, LOCK_PH-10), 1, border_radius=9)

        hx = px + LOCK_PW // 2
        hy = py + 28

        draw_outlined_text(surface, "[ ARCANE  LOCK ]",
                           FONT_MED, LOCK_LIT, LOCK_DIM, hx, hy,
                           outline=2, shadow=True)

        # Instruction
        inst = "← → select dial  ·  ↑ ↓ scroll  ·  ENTER/click UNLOCK"
        sub = FONT_TINY.render(inst, True, IRON)
        surface.blit(sub, sub.get_rect(center=(hx, hy + 20)))

        # Dials
        dial_w   = 80
        gap      = 20
        total    = LOCK_DIALS * dial_w + (LOCK_DIALS-1) * gap
        start_x  = px + (LOCK_PW - total) // 2
        dy_center = py + 155

        for i in range(LOCK_DIALS):
            dx = start_x + i * (dial_w + gap) + dial_w // 2
            is_sel  = (i == self._selected)
            is_corr = (self._current[i] == self._code[i])

            # Dial background
            dial_col  = LOCK_CORRECT if (self.solved and is_corr) else \
                        (LOCK_LIT if is_sel else LOCK_CELL_BG)
            bd_col    = LOCK_CORRECT if is_corr else (AMBER if is_sel else LOCK_CELL_BD)

            pygame.draw.rect(surface, dial_col,
                             (dx - dial_w//2, dy_center - 38, dial_w, 76),
                             border_radius=10)
            pygame.draw.rect(surface, bd_col,
                             (dx - dial_w//2, dy_center - 38, dial_w, 76), 2,
                             border_radius=10)

            # Symbol
            sym_font = load_font(28, "bold")
            sym_col  = WHITE if is_sel else BONE
            sym_txt  = LOCK_SYMBOLS[self._current[i]]
            ts = sym_font.render(sym_txt, True, sym_col)
            surface.blit(ts, ts.get_rect(center=(dx, dy_center)))

            # Ghost symbols above/below (peek)
            ghost_font = load_font(14, "regular")
            above = LOCK_SYMBOLS[(self._current[i] + 1) % len(LOCK_SYMBOLS)]
            below = LOCK_SYMBOLS[(self._current[i] - 1) % len(LOCK_SYMBOLS)]
            ga = ghost_font.render(above, True, (*LOCK_DIM, 160) if not is_sel else (*LOCK_LIT, 100))
            gb = ghost_font.render(below, True, (*LOCK_DIM, 160) if not is_sel else (*LOCK_LIT, 100))
            surface.blit(ga, ga.get_rect(center=(dx, dy_center - 26)))
            surface.blit(gb, gb.get_rect(center=(dx, dy_center + 26)))

            # Arrows
            arrow_col = LOCK_LIT if is_sel else LOCK_DIM
            # Up arrow
            ax, ay = dx, dy_center - 52
            pygame.draw.polygon(surface, arrow_col,
                                [(ax, ay-8),(ax-10, ay+4),(ax+10, ay+4)])
            # Down arrow
            ax2, ay2 = dx, dy_center + 52
            pygame.draw.polygon(surface, arrow_col,
                                [(ax2, ay2+8),(ax2-10, ay2-4),(ax2+10, ay2-4)])

            # Selection indicator
            if is_sel:
                pygame.draw.rect(surface, LOCK_LIT,
                                 (dx - dial_w//2 - 2, dy_center - 40, dial_w+4, 80),
                                 2, border_radius=11)

        # Hint (after 3 wrong attempts)
        hint_y = py + 230
        if self._hint_revealed and not self.solved:
            hint_parts = []
            for i in range(LOCK_DIALS):
                diff = (self._code[i] - self._current[i]) % len(LOCK_SYMBOLS)
                if diff == 0:
                    hint_parts.append("OK")
                elif diff <= len(LOCK_SYMBOLS)//2:
                    hint_parts.append(f"+{diff}")
                else:
                    hint_parts.append(f"-{len(LOCK_SYMBOLS)-diff}")
            hint_str = "HINT: " + "  ".join(hint_parts)
            ht = FONT_TINY.render(hint_str, True, AMBER)
            surface.blit(ht, ht.get_rect(center=(hx, hint_y)))
        elif not self.solved:
            att = FONT_TINY.render(f"Attempts: {self._attempts}  (hint at 3)", True, IRON)
            surface.blit(att, att.get_rect(center=(hx, hint_y)))

        # Submit / status
        foot_y = py + LOCK_PH - 40
        if self.solved:
            draw_outlined_text(surface, "** LOCK OPENED!  CLOAK ACTIVE **",
                               FONT_MED, LOCK_CORRECT, MOSS_DK, hx, foot_y - 10, outline=2)
            dm = FONT_TINY.render("Press SPACE to continue", True, IRON)
            surface.blit(dm, dm.get_rect(center=(hx, foot_y + 10)))
        else:
            # Button
            btn_col  = LOCK_LIT if (self.tick//15)%2==0 else LOCK_DIM
            btn_rect = pygame.Rect(hx - 70, foot_y - 18, 140, 36)
            pygame.draw.rect(surface, LOCK_DIAL_BG, btn_rect, border_radius=8)
            pygame.draw.rect(surface, btn_col, btn_rect, 2, border_radius=8)
            bt = FONT_HUD.render("[ UNLOCK ]", True, btn_col)
            surface.blit(bt, bt.get_rect(center=btn_rect.center))


# ══════════════════════════════════════════════════════════════════════════════
# DRAWING UTILITIES
# ══════════════════════════════════════════════════════════════════════════════
def draw_outlined_text(surface, text, font, colour, outline_col,
                       cx, cy, outline=3, shadow=True):
    if shadow:
        sh = font.render(text, True, (0,0,0))
        sh.set_alpha(150)
        surface.blit(sh, sh.get_rect(center=(cx+2, cy+3)))
    for ox in range(-outline, outline+1):
        for oy in range(-outline, outline+1):
            if ox == 0 and oy == 0: continue
            if ox*ox + oy*oy > outline*outline+1: continue
            ts = font.render(text, True, outline_col)
            surface.blit(ts, ts.get_rect(center=(cx+ox, cy+oy)))
    ts = font.render(text, True, colour)
    surface.blit(ts, ts.get_rect(center=(cx, cy)))

def draw_hud_text(surface, text, font, colour, x, y):
    s = font.render(text, True, (0,0,0)); s.set_alpha(180)
    surface.blit(s, (x+1, y+1))
    surface.blit(font.render(text, True, colour), (x, y))

def draw_panel(surface, x, y, w, h, fill=BG_PANEL,
               border=AMBER_DK, border2=None, radius=8):
    p = pygame.Surface((w, h), pygame.SRCALPHA)
    p.fill((*fill, 215))
    surface.blit(p, (x, y))
    pygame.draw.rect(surface, border, (x, y, w, h), 2, border_radius=radius)
    if border2:
        pygame.draw.rect(surface, border2,
                         (x+4, y+4, w-8, h-8), 1, border_radius=max(2,radius-4))

def draw_divider(surface, x1, y, x2, col=AMBER_DK, thick=1):
    pygame.draw.line(surface, col, (x1, y), (x2, y), thick)

def draw_sparkle(surface, x, y, size, col, tick, offset=0):
    angle = (tick*2+offset) % 360
    for i in range(4):
        a = math.radians(angle + i*90)
        pygame.draw.line(surface, col, (x,y),
                         (x+int(math.cos(a)*size), y+int(math.sin(a)*size)), 1)


# ══════════════════════════════════════════════════════════════════════════════
# BACKGROUND
# ══════════════════════════════════════════════════════════════════════════════
_bg_surf = (pygame.transform.scale(bg_image_raw, (WIDTH, HEIGHT))
            if bg_image_raw else None)
_scanlines = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
for _y in range(0, HEIGHT, 3):
    pygame.draw.line(_scanlines, (0,0,0,14), (0,_y), (WIDTH,_y))

def draw_background(tick, level=1):
    if _bg_surf:
        screen.blit(_bg_surf, (0,0))
        tint = (5,3,1,215) if level == 1 else (3,2,10,220)
        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill(tint)
        screen.blit(ov, (0,0))
    else:
        bg_col = (5,3,1) if level == 1 else (3,2,10)
        screen.fill(bg_col)
    screen.blit(_scanlines, (0,0))


# ══════════════════════════════════════════════════════════════════════════════
# MAZE DRAWING
# ══════════════════════════════════════════════════════════════════════════════
def _adj_open(grid, c, r, dc, dr):
    nc, nr = c+dc, r+dr
    if nr < 0 or nr >= len(grid) or nc < 0 or nc >= len(grid[0]):
        return False
    return grid[nr][nc] != '#'

def draw_maze(surface, grid, dots, pellets, tick, level=1):
    # Floor tiles
    wall_face_col = WALL_FACE if level == 1 else (22, 18, 48)
    floor_col     = FLOOR_BASE if level == 1 else (3, 2, 10)
    floor_line_c  = FLOOR_LINE if level == 1 else (12, 8, 28)
    pellet_draw_col = PELLET_COL if level == 1 else PURPLE

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == '#':
                continue
            rect = tile_rect(c, r)
            n    = _TILE_NOISE.get((c, r), 0)
            fv   = (floor_col[0]+n*4, floor_col[1]+n*2, floor_col[2]+n*3)
            pygame.draw.rect(surface, fv, rect)
            pygame.draw.line(surface, floor_line_c, rect.topleft, (rect.right, rect.top))
            pygame.draw.line(surface, floor_line_c, rect.topleft, (rect.left, rect.bottom))
            if n == 4:
                pygame.draw.rect(surface, FLOOR_STONE, rect.inflate(-8,-8))
            if n == 5:
                ox, oy = _CRACK_OFF.get((c,r),(0,0))
                mx, my = rect.centerx+ox, rect.centery+oy
                pygame.draw.line(surface, WALL_MORTAR, (mx-4,my-2),(mx+3,my+3), 1)

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch != '#':
                continue
            rect = tile_rect(c, r)
            n    = _TILE_NOISE.get((c,r), 0)
            wc   = (wall_face_col[0]+n, wall_face_col[1]+n, wall_face_col[2]+n*2)
            pygame.draw.rect(surface, wc, rect)
            pygame.draw.rect(surface, WALL_MORTAR, rect, 1)

            ob  = _adj_open(grid, c, r, 0,  1)
            ot  = _adj_open(grid, c, r, 0, -1)
            or_ = _adj_open(grid, c, r, 1,  0)
            ol  = _adj_open(grid, c, r,-1,  0)

            if ob:
                cap = pygame.Rect(rect.left+1, rect.bottom-5, rect.width-2, 4)
                cap_col = WALL_CAP if level == 1 else (55, 40, 90)
                pygame.draw.rect(surface, cap_col, cap)
                pygame.draw.line(surface, (120,96,55) if level==1 else (80,55,120),
                                 (rect.left+1, rect.bottom-5),
                                 (rect.right-2, rect.bottom-5), 1)
            if ot:
                pygame.draw.line(surface, WALL_LIGHT,
                                 (rect.left+1,rect.top+1),(rect.right-2,rect.top+1), 2)
            if or_:
                for i in range(4):
                    a = max(0, 50-i*12)
                    shade = (WALL_DARK[0]+a//5, WALL_DARK[1]+a//5, WALL_DARK[2]+a//5)
                    pygame.draw.line(surface, shade,
                                     (rect.right-1-i, rect.top+1),
                                     (rect.right-1-i, rect.bottom-2))
            if ol:
                pygame.draw.line(surface, WALL_LIGHT,
                                 (rect.left+1,rect.top+2),(rect.left+1,rect.bottom-2), 1)
            if n <= 1:
                mid = rect.centery
                pygame.draw.line(surface, WALL_MORTAR,
                                 (rect.left+2,mid),(rect.right-3,mid), 1)

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch != '#':
                continue
            rect = tile_rect(c, r)
            gs   = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
            for dc, dr, side in [(-1,0,'L'),(1,0,'R'),(0,-1,'T'),(0,1,'B')]:
                if is_wall(grid, c+dc, r+dr):
                    for i in range(4):
                        a = 15 - i*4
                        if side=='L': pygame.draw.line(gs,(60,42,18,a),(i,0),(i,TILE))
                        elif side=='R': pygame.draw.line(gs,(40,28,10,a),(TILE-1-i,0),(TILE-1-i,TILE))
                        elif side=='T': pygame.draw.line(gs,(70,50,22,a),(0,i),(TILE,i))
                        else: pygame.draw.line(gs,(28,18,8,a),(0,TILE-1-i),(TILE,TILE-1-i))
            surface.blit(gs, rect.topleft)

    for dc, dr in dots:
        cx = MAZE_OX + dc*TILE + TILE//2
        cy = MAZE_OY + dr*TILE + TILE//2
        dot_col = DOT_COL if level==1 else (100, 80, 180)
        pygame.draw.circle(surface, (0,0,0),  (cx+1,cy+1), 3)
        pygame.draw.circle(surface, dot_col,  (cx,cy), 3)
        pygame.draw.circle(surface, (240,225,190), (cx-1,cy-1), 1)

    pulse = 0.5 + 0.5*math.sin(tick*0.09)
    pr    = int(5 + 3*pulse)
    for pc, prow in pellets:
        cx = MAZE_OX + pc*TILE + TILE//2
        cy = MAZE_OY + prow*TILE + TILE//2
        for gr in range(pr+8, pr, -2):
            ga = int(26*(1-(gr-pr)/8.0))
            gs = pygame.Surface((gr*2,gr*2), pygame.SRCALPHA)
            pygame.draw.circle(gs, (*pellet_draw_col,ga),(gr,gr),gr)
            surface.blit(gs, (cx-gr,cy-gr))
        pygame.draw.circle(surface, pellet_draw_col, (cx,cy), pr)
        bright = AMBER_BRT if level==1 else (220, 180, 255)
        pygame.draw.circle(surface, bright,  (cx,cy), max(1,pr-2))
        for i in range(4):
            a  = math.radians(tick*3 + i*90)
            ex = cx + int(math.cos(a)*(pr+5))
            ey = cy + int(math.sin(a)*(pr+5))
            pygame.draw.line(surface, pellet_draw_col, (cx,cy),(ex,ey), 1)


# ══════════════════════════════════════════════════════════════════════════════
# POWER NOTIFICATION
# ══════════════════════════════════════════════════════════════════════════════
class PowerNotification:
    def __init__(self):
        self.messages = []

    def add(self, text, col, duration=110):
        self.messages.append({"text":text,"col":col,"timer":duration,"max":duration})

    def update_draw(self, surface):
        alive = []
        for i, msg in enumerate(self.messages):
            msg["timer"] -= 1
            if msg["timer"] > 0:
                alive.append(msg)
                alpha = int(255 * min(1.0, msg["timer"]/25))
                cy    = HEIGHT//2 - 90 - i*36
                ts    = load_font(26,"bold").render(msg["text"], True, msg["col"])
                ts.set_alpha(alpha)
                surface.blit(ts, ts.get_rect(center=(WIDTH//2, cy)))
        self.messages = alive

power_notify = PowerNotification()


# ══════════════════════════════════════════════════════════════════════════════
# PLAYER
# ══════════════════════════════════════════════════════════════════════════════
class Player:
    SPEED = 2.5
    HB    = int(TILE * 0.34)

    def __init__(self, col, row):
        self.col = col; self.row = row
        self.x   = float(MAZE_OX + col*TILE + TILE//2)
        self.y   = float(MAZE_OY + row*TILE + TILE//2)
        self.direction = "down"
        self.moving    = False
        self.anim_tick = 0
        self.score     = 0
        self.initials     = ["M","C"]
        self.initial_idx  = 0
        self.power_active = False
        self.power_timer  = 0
        self.POWER_DUR    = FPS * 6
        self.magnet_r     = TILE * 4
        self.cloaked      = False
        self.cloak_alpha  = 255
        self.flicker_tick = 0

    @property
    def current_initial(self):
        return self.initials[self.initial_idx % 2]

    def activate_power(self):
        self.power_active = True
        self.power_timer  = self.POWER_DUR
        self.cloaked      = (self.current_initial == "C")
        if self.current_initial == "M":
            power_notify.add("MAGNET ACTIVATED!", MAGNET_COL)
        else:
            power_notify.add("CLOAK ACTIVATED!", CLOAK_COL)

    def _passable(self, grid, nx, ny):
        hb = self.HB
        for px, py in [(nx-hb,ny-hb),(nx+hb,ny-hb),(nx-hb,ny+hb),(nx+hb,ny+hb)]:
            c = int((px - MAZE_OX) // TILE)
            r = int((py - MAZE_OY) // TILE)
            if is_wall(grid, c, r):
                return False
        return True

    def update(self, grid, dots, pellets, active_puzzle):
        if active_puzzle:
            return

        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]: dx=-self.SPEED; self.direction="left"
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx= self.SPEED; self.direction="right"
        if keys[pygame.K_UP]    or keys[pygame.K_w]: dy=-self.SPEED; self.direction="up"
        if keys[pygame.K_DOWN]  or keys[pygame.K_s]: dy= self.SPEED; self.direction="down"

        self.moving    = (dx != 0 or dy != 0)
        self.anim_tick = (self.anim_tick+1) if self.moving else 0

        if dx and self._passable(grid, self.x+dx, self.y):
            self.x += dx
        if dy and self._passable(grid, self.x, self.y+dy):
            self.y += dy

        self.col = int((self.x-MAZE_OX)//TILE)
        self.row = int((self.y-MAZE_OY)//TILE)

        def dist(tc,tr):
            return math.hypot((MAZE_OX+tc*TILE+TILE//2)-self.x,
                              (MAZE_OY+tr*TILE+TILE//2)-self.y)

        for dc,dr in list(dots):
            if dist(dc,dr) < TILE*0.56:
                dots.discard((dc,dr)); self.score += 10

        if self.power_active and self.current_initial=="M":
            for dc,dr in list(dots):
                if dist(dc,dr) < self.magnet_r:
                    dots.discard((dc,dr)); self.score += 10

        if self.cloaked:
            self.flicker_tick += 1
            if self.power_timer < FPS*1.5:
                self.cloak_alpha = 35 if (self.flicker_tick//7)%2==0 else 90
            else:
                self.cloak_alpha = 55

        if self.power_active:
            self.power_timer -= 1
            if self.power_timer <= 0:
                self.power_active = False
                self.cloaked      = False
                self.cloak_alpha  = 255
                self.initial_idx  = (self.initial_idx+1)%2
                power_notify.add(f"Next: [{self.current_initial}]", IRON)

        return None  # no puzzle triggered by movement alone

    def touch_pellet(self, pellets, puzzle_type):
        """Returns puzzle type to open if pellet touched, else None."""
        def dist(tc,tr):
            return math.hypot((MAZE_OX+tc*TILE+TILE//2)-self.x,
                              (MAZE_OY+tr*TILE+TILE//2)-self.y)
        for pc,pr in list(pellets):
            if dist(pc,pr) < TILE*0.60:
                pellets.discard((pc,pr))
                self.score += 50
                return puzzle_type
        return None

    def draw(self, surface, tick):
        ix, iy = int(self.x), int(self.y)

        if self.power_active and self.current_initial=="M":
            pulse   = 0.5+0.5*math.sin(tick*0.12)
            field_r = int(self.magnet_r*0.82)
            gs = pygame.Surface((field_r*2,field_r*2), pygame.SRCALPHA)
            pygame.draw.circle(gs,(*MAGNET_COL,int(16*pulse)),(field_r,field_r),field_r)
            pygame.draw.circle(gs,(*MAGNET_COL,35),(field_r,field_r),field_r,2)
            surface.blit(gs,(ix-field_r,iy-field_r))

        if self.cloaked:
            for cr in range(14,2,-4):
                cs = pygame.Surface((cr*2,cr*2), pygame.SRCALPHA)
                pygame.draw.circle(cs,(*CLOAK_COL,max(0,18-cr)),(cr,cr),cr)
                surface.blit(cs,(ix-cr,iy-cr))

        frame = get_player_frame(self.direction, self.anim_tick, idle=not self.moving)
        alpha = self.cloak_alpha if self.cloaked else 255

        if frame:
            f = frame.copy(); f.set_alpha(alpha)
            if self.power_active:
                hcol = MAGNET_COL if self.current_initial=="M" else CLOAK_COL
                pygame.draw.circle(surface, hcol, (ix,iy), TILE, 1)
            surface.blit(f, f.get_rect(center=(ix,iy)))
            ini  = self.current_initial
            bcol = MAGNET_COL if ini=="M" else CLOAK_COL
            bx   = ix + PLAYER_SIZE//2 - 8
            by   = iy - PLAYER_SIZE//2 - 2
            bdg  = pygame.Surface((13,13), pygame.SRCALPHA)
            pygame.draw.circle(bdg, (*bcol,200),(6,6),6)
            surface.blit(bdg,(bx,by))
            it = FONT_TINY.render(ini, True, WHITE)
            surface.blit(it, it.get_rect(center=(bx+6,by+6)))
        else:
            pygame.draw.circle(surface, AMBER, (ix,iy), 12)


# ══════════════════════════════════════════════════════════════════════════════
# ENEMY
# ══════════════════════════════════════════════════════════════════════════════
class Enemy:
    def __init__(self, col, row, speed=1.3):
        self.x   = float(MAZE_OX + col*TILE + TILE//2)
        self.y   = float(MAZE_OY + row*TILE + TILE//2)
        self.col = col; self.row = row
        self.direction  = random.choice([(1,0),(-1,0),(0,1),(0,-1)])
        self.move_timer = 0
        self.CHANGE_DIR = FPS * random.randint(1,3)
        self.speed      = speed

    def update(self, grid, player_cloaked):
        self.move_timer += 1
        if self.move_timer > self.CHANGE_DIR:
            choices = [(1,0),(-1,0),(0,1),(0,-1)]
            random.shuffle(choices)
            for d in choices:
                if not is_wall(grid, self.col+d[0], self.row+d[1]):
                    self.direction = d; break
            self.move_timer = 0
            self.CHANGE_DIR = FPS*random.randint(1,3)

        ddx,ddy = self.direction
        nx,ny = self.x+ddx*self.speed, self.y+ddy*self.speed
        if not is_wall(grid,int((nx-MAZE_OX)//TILE),int((self.y-MAZE_OY)//TILE)):
            self.x = nx
        else:
            self.direction=(-ddx,-ddy)
        if not is_wall(grid,int((self.x-MAZE_OX)//TILE),int((ny-MAZE_OY)//TILE)):
            self.y = ny
        else:
            self.direction=(-self.direction[0],-self.direction[1])
        self.col=int((self.x-MAZE_OX)//TILE)
        self.row=int((self.y-MAZE_OY)//TILE)

    def draw(self, surface, tick, level=1):
        pulse  = 0.75+0.25*math.sin(tick*0.1)
        r      = int(10*pulse)
        ix,iy  = int(self.x),int(self.y)
        col    = BLOOD if level==1 else (160, 50, 200)
        col_dk = BLOOD_DK if level==1 else (50, 10, 80)
        gs = pygame.Surface((r*4,r*4), pygame.SRCALPHA)
        pygame.draw.circle(gs,(*col,40),(r*2,r*2),r*2)
        surface.blit(gs,(ix-r*2,iy-r*2))
        pygame.draw.circle(surface, col,    (ix,iy), r)
        pygame.draw.circle(surface, col_dk, (ix,iy), r, 1)
        pygame.draw.circle(surface, (255,220,180),(ix-3,iy-2),2)
        pygame.draw.circle(surface, (255,220,180),(ix+4,iy-2),2)
        pygame.draw.circle(surface, (10,2,2),(ix-2,iy-2),1)
        pygame.draw.circle(surface, (10,2,2),(ix+5,iy-2),1)

    def collides(self, player):
        return (not player.cloaked and
                math.hypot(self.x-player.x,self.y-player.y) < TILE*0.60)


# ══════════════════════════════════════════════════════════════════════════════
# BUILD LEVEL
# ══════════════════════════════════════════════════════════════════════════════
def build_level(data, enemy_speed=1.3):
    grid = [list(row) for row in data]
    dots, pellets, enemies = set(), set(), []
    start = (1, 1)
    for r, row in enumerate(data):
        for c, ch in enumerate(row):
            if   ch == '.': dots.add((c,r))
            elif ch == 'P': pellets.add((c,r)); grid[r][c]=' '
            elif ch == 'S': start=(c,r); grid[r][c]=' '; dots.add((c,r))
            elif ch == 'E': enemies.append(Enemy(c,r, speed=enemy_speed)); grid[r][c]=' '
    return grid, dots, pellets, Player(*start), enemies


# ══════════════════════════════════════════════════════════════════════════════
# HUD
# ══════════════════════════════════════════════════════════════════════════════
def draw_hud(surface, player, dots_left, tick, level=1):
    pygame.draw.rect(surface, HUD_BG, (0,0,WIDTH,HUD_HEIGHT))
    pygame.draw.line(surface, HUD_LINE,   (0,HUD_HEIGHT),(WIDTH,HUD_HEIGHT), 1)
    pygame.draw.line(surface, (30,20,8),  (0,HUD_HEIGHT-1),(WIDTH,HUD_HEIGHT-1), 1)
    draw_hud_text(surface, f"SCORE  {player.score}", FONT_HUD, AMBER, 14, 12)
    ds = FONT_HUD.render(f"SOULS  {dots_left}", True, IRON)
    surface.blit(ds, ds.get_rect(center=(WIDTH//2 - 30, HUD_HEIGHT//2)))

    # Level indicator
    lv_col = AMBER if level==1 else LOCK_LIT
    lv = FONT_HUD.render(f"LVL {level}", True, lv_col)
    surface.blit(lv, lv.get_rect(center=(WIDTH//2 + 60, HUD_HEIGHT//2)))

    ini     = player.current_initial
    ini_col = MAGNET_COL if ini=="M" else CLOAK_COL
    ini_nm  = "MAGNET" if ini=="M" else "CLOAK"

    if player.power_active:
        pct   = player.power_timer / player.POWER_DUR
        bar_w = int(155*pct)
        pygame.draw.rect(surface,(28,18,8),(WIDTH-192,8,158,13),border_radius=4)
        pygame.draw.rect(surface,ini_col,  (WIDTH-191,9,bar_w,11),border_radius=3)
        if (tick//12)%2==0:
            pygame.draw.rect(surface,ini_col,(WIDTH-193,7,160,15),1,border_radius=4)
        act = FONT_TINY.render(f"[{ini}] {ini_nm} ACTIVE", True, ini_col)
        surface.blit(act,(WIDTH-191,23))
    else:
        nbox = pygame.Rect(WIDTH-185,5,174,34)
        pygame.draw.rect(surface,(18,12,6), nbox,border_radius=5)
        pygame.draw.rect(surface,ini_col,   nbox,1,border_radius=5)
        surface.blit(FONT_TINY.render("NEXT POWER:",True,(90,75,50)),(WIDTH-179,8))
        surface.blit(FONT_HUD.render(f"[{ini}] {ini_nm}",True,ini_col),(WIDTH-179,20))


# ══════════════════════════════════════════════════════════════════════════════
# SCREENS
# ══════════════════════════════════════════════════════════════════════════════
def menu_screen():
    tick = 0
    particles = [(random.randint(40,WIDTH-40), random.randint(60,HEIGHT-60),
                  random.uniform(0.3,1.0),
                  random.choice([AMBER,MOSS,IRON,FIRE])) for _ in range(16)]
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key==pygame.K_RETURN: return
        draw_background(tick)
        for px_,py_,spd,col in particles:
            fy    = (py_ - tick*spd*0.22) % HEIGHT
            alpha = int(55+45*math.sin(tick*0.04*spd))
            s_    = pygame.Surface((4,4),pygame.SRCALPHA)
            pygame.draw.circle(s_,(*col,alpha),(2,2),2)
            screen.blit(s_,(px_,fy))
        bw,bh = 500,86; bx,by = WIDTH//2-bw//2, 130
        draw_panel(screen,bx,by,bw,bh,fill=BG_PANEL,border=AMBER_DK,border2=MOSS_DK)
        draw_outlined_text(screen,"MINI  MAZE",FONT_TITLE,BONE,AMBER_DK,WIDTH//2,by+44,outline=3)
        sub_y = by+bh+22
        draw_outlined_text(screen,"—  INITIAL  POWER  —",FONT_MED,AMBER,AMBER_DK,
                           WIDTH//2,sub_y,outline=2,shadow=False)
        draw_sparkle(screen,WIDTH//2-190,sub_y,7,AMBER,tick,0)
        draw_sparkle(screen,WIDTH//2+190,sub_y,7,FIRE,tick,60)
        ly = sub_y+48
        for xi,(letter,name,col) in enumerate([("M","MAGNET",MAGNET_COL),("C","CLOAK",CLOAK_COL)]):
            bxx = WIDTH//2-160+xi*170
            br  = pygame.Rect(bxx,ly,148,44)
            pygame.draw.rect(screen,(22,14,6),br,border_radius=7)
            pygame.draw.rect(screen,col,br,1,border_radius=7)
            screen.blit(FONT_POWER.render(letter,True,col),
                        FONT_POWER.render(letter,True,col).get_rect(midleft=(bxx+12,ly+22)))
            screen.blit(FONT_SMALL.render(name,True,BONE),
                        FONT_SMALL.render(name,True,BONE).get_rect(midleft=(bxx+46,ly+22)))
        char_y = 500+int(4*math.sin(tick*0.07))
        if IDLE_FRONT:
            bw2=int(SPRITE_FRAME_W*SPRITE_SCALE*2.4); bh2=int(SPRITE_FRAME_H*SPRITE_SCALE*2.4)
            big=pygame.transform.smoothscale(IDLE_FRONT,(bw2,bh2))
            for gr in range(30,2,-6):
                gc=pygame.Surface((gr*2,gr*2),pygame.SRCALPHA)
                pygame.draw.circle(gc,(*FIRE,max(0,30-gr)),(gr,gr),gr)
                screen.blit(gc,(WIDTH//2-gr,char_y-gr+10))
            screen.blit(big,big.get_rect(center=(WIDTH//2,char_y)))
            pygame.draw.ellipse(screen,(0,0,0),(WIDTH//2-16,char_y+bh2//2-4,32,6))
        else:
            pygame.draw.circle(screen,AMBER,(WIDTH//2,char_y),28)
        if (tick//28)%2==0:
            draw_outlined_text(screen,"Press  ENTER  to  Start",FONT_MED,IRON,IRON_DK,
                               WIDTH//2,char_y+70+int(2*math.sin(tick*0.1)),
                               outline=2,shadow=False)
        ver=FONT_TINY.render("v3.0  ·  Dual Dungeon Edition  ·  M.C.",True,(60,48,28))
        screen.blit(ver,ver.get_rect(center=(WIDTH//2,HEIGHT-12)))
        pygame.display.flip(); clock.tick(FPS); tick+=1


GUIDELINES = [
    ("OBJECTIVE",   "Collect ALL soul orbs in the dungeon to win each level."),
    ("MOVEMENT",    "A/D = left/right   W = walk back   S = face forward"),
    ("ENEMIES",     "Avoid blood-red creatures — contact means Game Over."),
    ("POWER-UPS",   "Grab golden Rune Orbs to trigger your initial power!"),
    ("M  MAGNET",   "Solve the WIRE PUZZLE to unlock the magnet power."),
    ("C  CLOAK",    "You turn invisible — enemies cannot sense you (6s)."),
    ("WIRE PUZZLE", "Rotate pipes to connect SRC→DST  (Level 1 orbs)."),
    ("LOCK PUZZLE", "Scroll 4 dials to the correct symbols  (Level 2 orbs)."),
    ("LEVEL 2",     "Deeper crypts — faster enemies, purple theme, more orbs!"),
    ("CYCLE",       "Powers alternate  M → C → M → C  with each orb."),
]

def guidelines_screen():
    tick = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key==pygame.K_RETURN: return
        draw_background(tick)
        pw,ph = 710,590; px,py = WIDTH//2-pw//2, HEIGHT//2-ph//2-5
        draw_panel(screen,px,py,pw,ph,fill=BG_PANEL,border=AMBER_DK,border2=MOSS_DK,radius=12)
        draw_outlined_text(screen,"HOW  TO  PLAY",FONT_LARGE,BONE,AMBER_DK,
                           WIDTH//2,py+36,outline=2,shadow=False)
        sep=py+62
        draw_divider(screen,px+22,sep,px+pw-22,AMBER_DK)
        draw_divider(screen,px+22,sep+3,px+pw-22,MOSS_DK)
        gy=sep+12
        for i,(heading,body) in enumerate(GUIDELINES):
            if i%2==0:
                rs=pygame.Surface((pw-24,44),pygame.SRCALPHA); rs.fill((*BG_ROW_ALT,110))
                screen.blit(rs,(px+12,gy))
            hcol=(WIRE_LIT if heading=="WIRE PUZZLE" else
                  LOCK_LIT if heading=="LOCK PUZZLE" else
                  LOCK_LIT if heading=="LEVEL 2" else
                  MAGNET_COL if heading.startswith("M ") else
                  CLOAK_COL  if heading.startswith("C ") else AMBER)
            hs=FONT_HUD.render(heading,True,hcol)
            screen.blit(hs,hs.get_rect(midleft=(px+26,gy+13)))
            bs=FONT_TINY.render(body,True,IRON)
            screen.blit(bs,bs.get_rect(midleft=(px+26,gy+29)))
            gy+=45
        draw_divider(screen,px+22,gy+2,px+pw-22,MOSS_DK)
        if (tick//28)%2==0:
            draw_outlined_text(screen,"Press  ENTER  to  Play",FONT_MED,IRON,IRON_DK,
                               WIDTH//2,gy+28,outline=2,shadow=False)
        pygame.display.flip(); clock.tick(FPS); tick+=1


def level_transition_screen(next_level, score):
    tick = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN: return
        draw_background(tick, next_level)
        col = LOCK_LIT if next_level == 2 else AMBER
        draw_outlined_text(screen, f"LEVEL  {next_level}  BEGINS",
                           FONT_TITLE, col, AMBER_DK, WIDTH//2, HEIGHT//2 - 60, outline=3)
        if next_level == 2:
            sub = "The deeper crypts await... faster enemies, arcane locks."
        else:
            sub = "Return to the surface dungeon..."
        ss = FONT_MED.render(sub, True, BONE)
        screen.blit(ss, ss.get_rect(center=(WIDTH//2, HEIGHT//2)))
        sc = FONT_LARGE.render(f"Score so far:  {score}", True, AMBER)
        screen.blit(sc, sc.get_rect(center=(WIDTH//2, HEIGHT//2 + 50)))
        if (tick//28)%2==0:
            draw_outlined_text(screen,"Press  ENTER  to  continue",FONT_SMALL,IRON,IRON_DK,
                               WIDTH//2,HEIGHT//2+100,outline=2,shadow=False)
        pygame.display.flip(); clock.tick(FPS); tick+=1


def game_over_screen(score):
    tick=0
    while True:
        for event in pygame.event.get():
            if event.type==pygame.QUIT: pygame.quit(); sys.exit()
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_RETURN: return "retry"
                if event.key==pygame.K_ESCAPE: return "menu"
        draw_background(tick)
        draw_outlined_text(screen,"GAME  OVER",FONT_TITLE,BLOOD,BLOOD_DK,
                           WIDTH//2,HEIGHT//2-65,outline=3)
        sc=FONT_LARGE.render(f"Score:  {score}",True,AMBER)
        screen.blit(sc,sc.get_rect(center=(WIDTH//2,HEIGHT//2+10)))
        if (tick//28)%2==0:
            draw_outlined_text(screen,"ENTER = Retry      ESC = Menu",
                               FONT_SMALL,IRON,IRON_DK,WIDTH//2,HEIGHT//2+60,
                               outline=2,shadow=False)
        pygame.display.flip(); clock.tick(FPS); tick+=1

def win_screen(score):
    tick=0
    while True:
        for event in pygame.event.get():
            if event.type==pygame.QUIT: pygame.quit(); sys.exit()
            if event.type==pygame.KEYDOWN: return "menu"
        draw_background(tick)
        draw_sparkle(screen,WIDTH//2-170,HEIGHT//2-65,10,AMBER,tick,0)
        draw_sparkle(screen,WIDTH//2+170,HEIGHT//2-65,10,MOSS,tick,45)
        draw_sparkle(screen,WIDTH//2,HEIGHT//2-120,12,LOCK_LIT,tick,22)
        draw_outlined_text(screen,"ALL  DUNGEONS  CLEARED!",FONT_TITLE,MOSS,MOSS_DK,
                           WIDTH//2,HEIGHT//2-65,outline=3)
        sc=FONT_LARGE.render(f"Final Score:  {score}",True,AMBER)
        screen.blit(sc,sc.get_rect(center=(WIDTH//2,HEIGHT//2+10)))
        sub = FONT_MED.render("Both levels conquered — you are legend.", True, BONE)
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 50)))
        if (tick//28)%2==0:
            draw_outlined_text(screen,"Press any key to continue",
                               FONT_SMALL,IRON,IRON_DK,WIDTH//2,HEIGHT//2+90,
                               outline=2,shadow=False)
        pygame.display.flip(); clock.tick(FPS); tick+=1


# ══════════════════════════════════════════════════════════════════════════════
# GAME LOOP  (supports level param)
# ══════════════════════════════════════════════════════════════════════════════
def game_loop(level=1, carry_score=0):
    level_data   = LEVEL_1 if level == 1 else LEVEL_2
    enemy_speed  = 1.3 if level == 1 else 1.85   # Level 2 is faster!
    puzzle_type  = "wire" if level == 1 else "lock"

    grid, dots, pellets, player, enemies = build_level(level_data, enemy_speed)
    player.score = carry_score

    # Puzzle instances
    wire_puzzle = WirePuzzle()
    lock_puzzle = LockPuzzle()

    def active_puzzle():
        if wire_puzzle.active: return wire_puzzle
        if lock_puzzle.active: return lock_puzzle
        return None

    tick = 0
    power_notify.messages.clear()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu", player.score
                if event.key == pygame.K_p:
                    if level == 1:
                        level_transition_screen(2, player.score)
                        return "next_level", player.score
                    else:
                        return "win", player.score
                # Wire puzzle dismiss
                if event.key == pygame.K_SPACE and wire_puzzle.active:
                    if wire_puzzle.solved:
                        wire_puzzle.active = False
                        player.activate_power()
                # Lock puzzle controls & dismiss
                if lock_puzzle.active:
                    lock_puzzle.handle_event(event)
                    if event.key == pygame.K_SPACE and lock_puzzle.solved:
                        lock_puzzle.active = False
                        player.activate_power()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if wire_puzzle.active:
                    wire_puzzle.handle_click(*event.pos)
                elif lock_puzzle.active:
                    lock_puzzle.handle_event(event)

        wire_puzzle.update()
        lock_puzzle.update()

        # Auto-dismiss on flash end
        if wire_puzzle.active and wire_puzzle.solved and wire_puzzle.flash == 0:
            wire_puzzle.active = False
            player.activate_power()
        if lock_puzzle.active and lock_puzzle.solved and lock_puzzle.flash == 0:
            lock_puzzle.active = False
            player.activate_power()

        ap = active_puzzle()
        player.update(grid, dots, pellets, ap)

        # Pellet touch check (only when no puzzle active)
        if not ap:
            triggered = player.touch_pellet(pellets, puzzle_type)
            if triggered == "wire":
                wire_puzzle.open()
            elif triggered == "lock":
                lock_puzzle.open()

        for enemy in enemies:
            enemy.update(grid, player.cloaked)
            if not ap and enemy.collides(player):
                result = game_over_screen(player.score)
                return result, player.score

        if not dots:
            if level == 1:
                level_transition_screen(2, player.score)
                return "next_level", player.score
            else:
                return "win", player.score

        draw_background(tick, level)
        draw_maze(screen, grid, dots, pellets, tick, level)
        for enemy in enemies:
            enemy.draw(screen, tick, level)
        player.draw(screen, tick)
        draw_hud(screen, player, len(dots), tick, level)
        power_notify.update_draw(screen)
        wire_puzzle.draw(screen)
        lock_puzzle.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)
        tick += 1


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
def main():
    state = "menu"
    carry_score = 0
    while True:
        if   state == "menu":
            menu_screen()
            state = "guidelines"
            carry_score = 0
        elif state == "guidelines":
            guidelines_screen()
            state = "game_l1"
        elif state == "game_l1":
            result, carry_score = game_loop(level=1, carry_score=carry_score)
            if result == "next_level":
                state = "game_l2"
            elif result == "retry":
                state = "game_l1"
                carry_score = 0
            else:
                state = "menu"
                carry_score = 0
        elif state == "game_l2":
            result, carry_score = game_loop(level=2, carry_score=carry_score)
            if result == "win":
                win_screen(carry_score)
                state = "menu"
                carry_score = 0
            elif result == "retry":
                state = "game_l2"
            else:
                state = "menu"
                carry_score = 0

if __name__ == "__main__":
    main()