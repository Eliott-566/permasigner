from kandinsky import fill_rect, draw_string
from ion import keydown, KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN, KEY_OK, KEY_EXE, KEY_BACKSPACE
from time import sleep
from random import randint

SCREEN_W = 320
SCREEN_H = 222
GRID_N = 8
CELL = 20
GRID_X = 8
GRID_Y = 28
PANEL_X = 186

BG = (248, 244, 236)
GRID_BG = (224, 218, 205)
GRID_LINE = (181, 171, 156)
EMPTY = (238, 232, 220)
TEXT = (48, 45, 42)
BLUE = (54, 118, 255)
GREEN = (39, 169, 92)
RED = (224, 74, 74)
ORANGE = (246, 166, 35)
PURPLE = (153, 91, 214)
CYAN = (43, 184, 204)
YELLOW = (245, 211, 68)
DARK = (68, 63, 58)
WHITE = (255, 255, 255)

COLORS = [BLUE, GREEN, RED, ORANGE, PURPLE, CYAN, YELLOW]

# Pieces are defined as coordinates in a compact local grid.
# Small pieces appear more often so a complete game stays playable.
PIECES = [
    [(0, 0)],
    [(0, 0), (1, 0)],
    [(0, 0), (0, 1)],
    [(0, 0), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (0, 2)],
    [(0, 0), (1, 0), (0, 1)],
    [(0, 0), (1, 0), (1, 1)],
    [(1, 0), (0, 1), (1, 1)],
    [(0, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (1, 1)],
    [(1, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (0, 1), (0, 2), (1, 2)],
    [(1, 0), (1, 1), (1, 2), (0, 2)],
    [(0, 0), (1, 0), (1, 1), (2, 1)],
    [(1, 0), (2, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (3, 0)],
    [(0, 0), (0, 1), (0, 2), (0, 3)],
    [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)],
    [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)],
    [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)],
    [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)],
    [(2, 0), (2, 1), (0, 2), (1, 2), (2, 2)],
    [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)],
]


def block(color, x, y, size):
    fill_rect(x, y, size, size, color)
    fill_rect(x, y, size, 2, lighten(color))
    fill_rect(x, y, 2, size, lighten(color))
    fill_rect(x + size - 2, y, 2, size, darken(color))
    fill_rect(x, y + size - 2, size, 2, darken(color))


def lighten(color):
    return ((color[0] + 255) // 2, (color[1] + 255) // 2, (color[2] + 255) // 2)


def darken(color):
    return (color[0] // 2, color[1] // 2, color[2] // 2)


def max_xy(shape, index):
    value = shape[0][index]
    for p in shape:
        if p[index] > value:
            value = p[index]
    return value


def new_piece():
    shape = PIECES[randint(0, len(PIECES) - 1)]
    copy = []
    for x, y in shape:
        copy.append((x, y))
    return {"shape": copy, "color": COLORS[randint(0, len(COLORS) - 1)]}


class Game:
    def __init__(self):
        self.best = 0
        self.reset()

    def reset(self):
        self.grid = []
        for _ in range(GRID_N):
            self.grid.append([None, None, None, None, None, None, None, None])
        self.pieces = [new_piece(), new_piece(), new_piece()]
        self.selected = 0
        self.cx = 3
        self.cy = 3
        self.score = 0
        self.game_over = False
        self.message = "Place les blocs !"
        self.last_ghost = []
        self.draw_all()

    def valid_at(self, shape, ox, oy):
        for x, y in shape:
            gx = ox + x
            gy = oy + y
            if gx < 0 or gx >= GRID_N or gy < 0 or gy >= GRID_N:
                return False
            if self.grid[gy][gx] is not None:
                return False
        return True

    def any_move(self):
        for piece in self.pieces:
            if piece is None:
                continue
            shape = piece["shape"]
            for y in range(GRID_N):
                for x in range(GRID_N):
                    if self.valid_at(shape, x, y):
                        return True
        return False

    def clear_lines(self):
        rows = []
        cols = []
        for y in range(GRID_N):
            full = True
            for x in range(GRID_N):
                if self.grid[y][x] is None:
                    full = False
            if full:
                rows.append(y)
        for x in range(GRID_N):
            full = True
            for y in range(GRID_N):
                if self.grid[y][x] is None:
                    full = False
            if full:
                cols.append(x)
        for y in rows:
            for x in range(GRID_N):
                self.grid[y][x] = None
        for x in cols:
            for y in range(GRID_N):
                self.grid[y][x] = None
        return len(rows) + len(cols)

    def place(self):
        if self.game_over:
            self.reset()
            return
        piece = self.pieces[self.selected]
        if piece is None:
            return
        shape = piece["shape"]
        if not self.valid_at(shape, self.cx, self.cy):
            self.set_message("Impossible ici")
            return
        for x, y in shape:
            self.grid[self.cy + y][self.cx + x] = piece["color"]
        lines = self.clear_lines()
        self.score += len(shape) + lines * lines * 10 + lines * 5
        if self.score > self.best:
            self.best = self.score
        self.pieces[self.selected] = None
        if self.pieces[0] is None and self.pieces[1] is None and self.pieces[2] is None:
            self.pieces = [new_piece(), new_piece(), new_piece()]
            self.message = "Nouveaux blocs"
        elif lines > 0:
            self.message = str(lines) + " ligne(s) !"
        else:
            self.message = "Bien joue"
        self.choose_existing_piece()
        if not self.any_move():
            self.end_game()
            return
        self.draw_all()

    def end_game(self):
        self.game_over = True
        self.message = "Perdu ! OK/EXE"
        self.last_ghost = []
        self.draw_all()

    def choose_existing_piece(self):
        if self.pieces[self.selected] is not None:
            return
        for i in range(3):
            if self.pieces[i] is not None:
                self.selected = i
                return

    def fit_cursor(self):
        piece = self.pieces[self.selected]
        if piece is None:
            return
        max_x = max_xy(piece["shape"], 0)
        max_y = max_xy(piece["shape"], 1)
        if self.cx + max_x >= GRID_N:
            self.cx = GRID_N - max_x - 1
        if self.cy + max_y >= GRID_N:
            self.cy = GRID_N - max_y - 1
        if self.cx < 0:
            self.cx = 0
        if self.cy < 0:
            self.cy = 0

    def move_cursor(self, dx, dy):
        if self.game_over:
            return
        old_cells = self.last_ghost
        old_x = self.cx
        old_y = self.cy
        self.cx += dx
        self.cy += dy
        self.fit_cursor()
        if self.cx == old_x and self.cy == old_y:
            return
        self.redraw_cells(old_cells)
        self.draw_ghost()

    def next_piece(self, delta):
        if self.game_over:
            return
        start = self.selected
        old_cells = self.last_ghost
        for _ in range(3):
            self.selected = (self.selected + delta) % 3
            if self.pieces[self.selected] is not None:
                self.fit_cursor()
                self.redraw_cells(old_cells)
                self.draw_panel()
                self.draw_ghost()
                self.set_message("Bloc " + str(self.selected + 1))
                return
        self.selected = start

    def draw_all(self):
        fill_rect(0, 0, SCREEN_W, SCREEN_H, BG)
        draw_string("BLOCK BLAST", 8, 4, DARK, BG)
        self.draw_header()
        self.draw_grid()
        self.draw_panel()
        self.draw_message()
        self.draw_footer()
        if self.game_over:
            self.draw_game_over_screen()

    def draw_header(self):
        fill_rect(186, 0, 134, 42, BG)
        draw_string("Score " + str(self.score), 186, 4, TEXT, BG)
        draw_string("Best " + str(self.best), 186, 22, TEXT, BG)

    def draw_message(self):
        fill_rect(8, 193, 170, 15, BG)
        draw_string(self.message, 8, 195, TEXT, BG)

    def draw_footer(self):
        fill_rect(8, 208, 108, 14, BG)
        draw_string("OK poser", 8, 209, DARK, BG)

    def set_message(self, message):
        self.message = message
        self.draw_message()

    def draw_grid(self):
        fill_rect(GRID_X - 2, GRID_Y - 2, GRID_N * CELL + 4, GRID_N * CELL + 4, GRID_LINE)
        fill_rect(GRID_X, GRID_Y, GRID_N * CELL, GRID_N * CELL, GRID_BG)
        for y in range(GRID_N):
            for x in range(GRID_N):
                self.draw_cell(x, y)
        self.draw_ghost()

    def draw_cell(self, x, y):
        px = GRID_X + x * CELL
        py = GRID_Y + y * CELL
        fill_rect(px + 1, py + 1, CELL - 2, CELL - 2, EMPTY)
        color = self.grid[y][x]
        if color is not None:
            block(color, px + 2, py + 2, CELL - 4)

    def redraw_cells(self, cells):
        for x, y in cells:
            if 0 <= x < GRID_N and 0 <= y < GRID_N:
                self.draw_cell(x, y)

    def draw_ghost(self):
        self.last_ghost = []
        if self.game_over:
            return
        piece = self.pieces[self.selected]
        if piece is None:
            return
        ok = self.valid_at(piece["shape"], self.cx, self.cy)
        border = GREEN
        if not ok:
            border = RED
        for x, y in piece["shape"]:
            gx = self.cx + x
            gy = self.cy + y
            self.last_ghost.append((gx, gy))
            px = GRID_X + gx * CELL
            py = GRID_Y + gy * CELL
            fill_rect(px, py, CELL, 2, border)
            fill_rect(px, py + CELL - 2, CELL, 2, border)
            fill_rect(px, py, 2, CELL, border)
            fill_rect(px + CELL - 2, py, 2, CELL, border)

    def draw_panel(self):
        fill_rect(PANEL_X - 4, 42, SCREEN_W - PANEL_X + 4, 176, BG)
        draw_string("Blocs", PANEL_X, 45, TEXT, BG)
        for i in range(3):
            y = 65 + i * 42
            if i == self.selected and not self.game_over:
                fill_rect(PANEL_X - 3, y - 3, 125, 39, DARK)
                fill_rect(PANEL_X - 1, y - 1, 121, 35, BG)
            draw_string(str(i + 1), PANEL_X + 104, y + 8, DARK, BG)
            piece = self.pieces[i]
            if piece is None:
                draw_string("pose", PANEL_X + 18, y + 8, GRID_LINE, BG)
            else:
                self.draw_piece_preview(piece, PANEL_X + 8, y + 4, 9)
        if self.game_over:
            draw_string("Partie finie", PANEL_X, 187, RED, BG)
        else:
            draw_string("EXE: choisir", PANEL_X, 187, DARK, BG)
            draw_string("Back: choisir", PANEL_X, 201, DARK, BG)

    def draw_game_over_screen(self):
        x = 35
        y = 54
        w = 250
        h = 116
        fill_rect(x, y, w, h, DARK)
        fill_rect(x + 3, y + 3, w - 6, h - 6, WHITE)
        fill_rect(x + 3, y + 3, w - 6, 5, RED)
        draw_string("GAME OVER", x + 72, y + 18, RED, WHITE)
        draw_string("Plus aucun bloc", x + 50, y + 42, TEXT, WHITE)
        draw_string("ne peut etre pose", x + 44, y + 58, TEXT, WHITE)
        draw_string("Score: " + str(self.score), x + 74, y + 78, DARK, WHITE)
        draw_string("Best: " + str(self.best), x + 80, y + 94, DARK, WHITE)
        draw_string("OK/EXE rejouer", x + 54, y + 108, RED, WHITE)

    def draw_piece_preview(self, piece, x0, y0, size):
        shape = piece["shape"]
        w = max_xy(shape, 0) + 1
        h = max_xy(shape, 1) + 1
        ox = (5 - w) * size // 2
        oy = (3 - h) * size // 2
        for x, y in shape:
            block(piece["color"], x0 + ox + x * size, y0 + oy + y * size, size - 1)


def wait_release():
    while keydown(KEY_LEFT) or keydown(KEY_RIGHT) or keydown(KEY_UP) or keydown(KEY_DOWN) or keydown(KEY_OK) or keydown(KEY_EXE) or keydown(KEY_BACKSPACE):
        sleep(0.03)


def main():
    game = Game()
    while True:
        if keydown(KEY_LEFT):
            game.move_cursor(-1, 0)
            wait_release()
        elif keydown(KEY_RIGHT):
            game.move_cursor(1, 0)
            wait_release()
        elif keydown(KEY_UP):
            game.move_cursor(0, -1)
            wait_release()
        elif keydown(KEY_DOWN):
            game.move_cursor(0, 1)
            wait_release()
        elif keydown(KEY_OK):
            game.place()
            wait_release()
        elif keydown(KEY_EXE):
            if game.game_over:
                game.reset()
            else:
                game.next_piece(1)
            wait_release()
        elif keydown(KEY_BACKSPACE):
            game.next_piece(1)
            wait_release()
        sleep(0.03)


main()
