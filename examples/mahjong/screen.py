"""Shared hit testing and incremental drawing for the 960 x 540 panel."""
from game import Game, NAMES
from tiles import (DX, DY, W, H, WIDTH, HEIGHT, UPPER_WIDTH, UPPER_HEIGHT,
                   GROUND, INK, PAPER, draw_tile, rounded)

BATTERY = (65, 43, 80, 36)
USB_POWER = "USB"
WIN = (208, 36, 548, 468)
NAME = (8, 190, 192, 28)
TOGGLE = (20, 422, 168, 64)
# All screen rectangles use (left, top, width, height) in landscape pixels.
CONFIRM_ACTIONS = ("Restart", "New Deal")
BUTTONS = ("Undo", "Hint") + CONFIRM_ACTIONS
BUTTON_X, BUTTON_Y = 855, 96
BUTTON_STEP = 116
BUTTON_W, BUTTON_H = 158, 90
# Only the button interiors change while confirming a destructive action.
PROMPT = (788, 294, 132, 68)
HINT_MESSAGE = (788, 178, 132, 68)
MESSAGES = ("pairs left", "Cleared!", "No moves")


def draw_usb(d, x, y):
    """Draw a USB-A plug with a short cable and two contact holes."""
    d.fill_rect(x, y+15, 18, 6, INK)
    d.fill_rect(x+13, y+11, 10, 14, INK)
    rounded(d, x+20, y+1, 38, 34, 5, INK)
    d.fill_rect(x+58, y+6, 22, 24, INK)
    d.fill_rect(x+58, y+9, 19, 18, PAPER)
    for offset in (11, 21):
        d.fill_rect(x+66, y+offset, 6, 4, INK)
    # White USB trident on the grip.
    d.fill_rect(x+28, y+17, 21, 2, PAPER)
    d.fill_circle(x+28, y+18, 3, PAPER)
    d.fill_triangle(x+47, y+14, x+53, y+18, x+47, y+22, PAPER)
    for i in range(7):
        d.fill_rect(x+31+i, y+16-i, 3, 2, PAPER)
        d.fill_rect(x+36+i, y+18+i, 3, 2, PAPER)
    d.fill_circle(x+39, y+10, 2, PAPER)
    d.fill_rect(x+43, y+23, 5, 5, PAPER)


def button_center(name):
    """Share control positions between artwork, scripted taps and touch."""
    return BUTTON_X, BUTTON_Y + BUTTONS.index(name) * BUTTON_STEP


def button_at(x, y):
    """Leave the gaps between buttons inactive."""
    for name in BUTTONS:
        cx, cy = button_center(name)
        if (cx - BUTTON_W//2 <= x < cx + BUTTON_W//2 and
                cy - BUTTON_H//2 <= y < cy + BUTTON_H//2):
            return name
    return None


def origin(position):
    """Map half-grid steps to the face's top left in landscape pixels.

    The base starts at (210, 38). An odd y puts a raised tile halfway
    between base rows. The layer controls draw order, not pixel offset.
    """
    x, y, _ = position
    return 210 + x*DX//2, 38 + y*DY//2


def bounds(regions):
    """Enclose a nonempty list of (x, y, width, height) rectangles."""
    x = min(r[0] for r in regions)
    y = min(r[1] for r in regions)
    return (x, y, max(r[0]+r[2] for r in regions)-x,
            max(r[1]+r[3] for r in regions)-y)


def add_region(regions, rect):
    """Combine adjacent changes only when their bounding box wastes little area."""
    x, y, w, h = rect
    i = 0
    while i < len(regions):
        u, v, a, b = regions[i]
        left, top = min(x, u), min(y, v)
        width = max(x+w, u+a) - left
        height = max(y+h, v+b) - top
        # Allow up to 10% more area than the sum of the two requests.
        # Restart the scan after a merge because the larger box may now
        # reach a rectangle that was too far away on the first pass.
        if width*height*10 <= 11*(w*h + a*b):
            regions.pop(i)
            x, y, w, h = left, top, width, height
            i = 0
        else:
            i += 1
    regions.append((x, y, w, h))


class Screen:
    """Translate landscape taps into game actions and framebuffer changes.

    The device and the desktop supply the same drawing methods. The caller
    decides when to send changed pixels to the physical panel.
    """
    def __init__(self, display, assets, index=0, saves=None):
        self.d = display
        self.saves = saves
        saved = saves.load() if saves else None
        self.game, self.shaded = saved or (Game(index), False)
        self.last_index = None
        self.previous = None
        self.counter = None
        self.last_shaded = None
        self.battery = None
        self.pending = self.last_pending = None
        self.no_moves_hint = self.last_no_moves_hint = False
        self._load_assets(assets)

    def _load_assets(self, assets):
        """Read ui.bin in the same order as preview.assets() writes it."""
        # Each byte holds two pixels, left pixel in the low four bits.
        # Cache the graphics so taps require no further flash reads.
        self.title = assets.read(192*144//2)
        self.buttons = assets.read(164*448//2)
        self.digits = [assets.read(44*94//2) for _ in range(10)]
        self.labels = [assets.read(192*44//2) for _ in MESSAGES]
        size = TOGGLE[2]*TOGGLE[3]//2
        self.toggles = [assets.read(size) for _ in range(2)]
        self.names = [assets.read(NAME[2]*NAME[3]//2) for _ in NAMES]
        self.win = assets.read(WIN[2]*WIN[3]//2)
        size = PROMPT[2]*PROMPT[3]//2
        self.prompts = [assets.read(size) for _ in range(1 + len(CONFIRM_ACTIONS))]
        size = HINT_MESSAGE[2]*HINT_MESSAGE[3]//2
        self.no_moves_label = assets.read(size)
        if len(self.no_moves_label) != size:
            raise ValueError("Update /mahjong/ui.bin for the Hint message")

    def hit(self, x, y):
        """Search faces front to back. Shadows are outside the hit targets.

        Even a blocked tile intercepts the tap. Game.tap checks legality
        after we establish which face the player touched.
        """
        g = self.game
        for i in range(len(g.faces)-1, -1, -1):
            if g.mask & (1 << i):
                u, v = origin(g.board.positions[i])
                if u <= x < u+W and v <= y < v+H:
                    return i
        return None

    def tap(self, x, y):
        """Route a tap to the display option, a game control or a tile."""
        button = button_at(x, y)
        if self.pending:
            # The original button becomes Cancel, so a double tap is safe.
            # Consume any outside tap without also playing a tile or Undo.
            action = self.pending
            self.pending = None
            if button in CONFIRM_ACTIONS and button != action:
                self.game.control(action)
            return self.paint()
        if button:
            if button in CONFIRM_ACTIONS:
                self.pending = button
            else:
                self.game.control(button)
                if button == "Hint":
                    self.no_moves_hint = bool(self.game.mask and not self.game.hint)
            return self.paint()
        u, v, w, h = TOGGLE
        if u <= x < u+w and v <= y < v+h:
            self.shaded = not self.shaded
            return self.paint()
        i = self.hit(x, y)
        if i is not None:
            self.game.tap(i)
            return self.paint()

    def paint_battery(self, level, force=False):
        """Show estimated USB power, zero to five bars, or an unknown dash."""
        if not force and level == self.battery:
            return None
        self.battery = level
        d = self.d
        x, y, w, h = BATTERY
        # Clear the previous silhouette when switching between icon shapes.
        d.fill_rect(x, y, w, h, GROUND)
        if level == USB_POWER:
            draw_usb(d, x, y)
            return [BATTERY]
        rounded(d, x, y, w-7, h, 6, INK)
        rounded(d, x+3, y+3, w-13, h-6, 3, PAPER)
        d.fill_rect(x+w-7, y+11, 7, 14, INK)
        if level is None:
            d.fill_rect(x+27, y+16, 19, 4, INK)
        else:
            for i in range(level):
                d.fill_rect(x+6+13*i, y+6, 10, 24, INK)
        return [BATTERY]

    def paint(self):
        """Return a list of changed rectangles, or None if nothing needs refreshing."""
        d, g = self.d, self.game
        if self.saves:
            self.saves.save(g, self.shaded)
        first = self.previous is None
        if first:
            d.fill_rect(0, 0, 960, 540, GROUND)
            self.paint_battery(self.battery, force=True)
            d.copy_bitmap(self.title, 8, 96, 192, 144)
            d.copy_bitmap(self.buttons, 772, 46, 164, 448)

        updates = self._paint_board(first)
        self._paint_sidebar(updates, first)
        self._paint_counter(updates)
        self._paint_buttons(updates, first)
        if first:
            return [(0, 0, 960, 540)]
        return updates or None

    def _tile_state(self):
        """Map each visible position to the arguments after x, y in draw_tile."""
        g = self.game
        # Key by position because the same index can move on New Deal.
        # Coverage affects which tiles are playable, but leaves their ink
        # unchanged. Only the removed tile's footprint needs refreshing.
        current = {}
        for i, pos in enumerate(g.board.positions):
            if g.mask & (1 << i):
                current[pos] = (g.faces[i], i == g.selected or i in g.hint,
                                pos[2], self.shaded and not pos[2])

        return current

    def _paint_board(self, first):
        """Repair the playfield and return the regions to send to the panel."""
        d = self.d
        current = self._tile_state()
        old = self.previous or {}
        # Keep framebuffer damage separate from panel updates.
        # Repainting an unchanged neighbor can repair the buffer without
        # expanding a panel update.
        updates = []
        damage = []
        # Merging depends on visit order. Keep it stable across restarts.
        for pos in sorted(set(old) | set(current)):
            before, after = old.get(pos), current.get(pos)
            if before == after:
                continue
            x, y = origin(pos)
            w, h = (UPPER_WIDTH, UPPER_HEIGHT) if pos[2] else (WIDTH, HEIGHT)
            damage.append((x, y, w, h))
            if before and after and before[0] == after[0] and before[2:] == after[2:]:
                # Only the highlight changed. The outer two pixels of
                # border and the shadow look identical in both states.
                add_region(updates, (x+2, y+2, W-4, H-4))
            else:
                d.fill_rect(x, y, w, h, GROUND)
                add_region(updates, (x, y, w, h))

        # Each show() has a fixed cost. For widespread changes such as
        # shading the base, use a single board rectangle as a compromise.
        if len(damage) >= 12:
            updates = [bounds(updates)]
        elif len(updates) == 2 and len(old) - len(current) == 2 and self.game.history:
            # A match records the tiles in tap order. Keep adjacent tiles
            # merged, but send separate footprints in that same tap order.
            first_tile, _ = self.game.history[-1]
            if updates[1][:2] == origin(self.game.board.positions[first_tile]):
                updates.reverse()
        elif len(updates) > 1:
            # For other changes, shorter regions usually finish sooner.
            updates.sort(key=lambda rect: (rect[3], rect[1], rect[0]))

        # On Undo or a fresh deal after a win, erase the entire illustration
        # before restoring tiles. The empty dictionary denotes a cleared board.
        if not first and not old and current:
            d.fill_rect(WIN[0], WIN[1], WIN[2], WIN[3], GROUND)
            updates = [WIN]

        self._redraw_tiles(current, damage)
        self.previous = current

        # Replace the playfield just once on victory, keeping controls live.
        if not current and (first or old):
            d.copy_bitmap(self.win, *WIN)
            updates = [WIN]
        return updates

    def _redraw_tiles(self, current, damage):
        """Restore overlapping artwork from the bottom layer up."""
        # Raised shadows cross column boundaries. Restore intersecting tiles
        # in paint order, including later tiles touched by each redraw.
        for pos in self.game.board.positions:
            if pos not in current:
                continue
            x, y = origin(pos)
            w, h = (UPPER_WIDTH, UPPER_HEIGHT) if pos[2] else (WIDTH, HEIGHT)
            for u, v, a, b in damage:
                if x < u+a and u < x+w and y < v+b and v < y+h:
                    draw_tile(self.d, x, y, *current[pos])
                    damage.append((x, y, w, h))
                    break

    def _paint_sidebar(self, updates, first):
        """The layout name and shade toggle can change independently."""
        d, g = self.d, self.game
        if first or self.last_index != g.index:
            d.copy_bitmap(self.names[g.index], *NAME)
            updates.append(NAME)
            self.last_index = g.index

        if first or self.last_shaded != self.shaded:
            d.copy_bitmap(self.toggles[int(self.shaded)], *TOGGLE)
            updates.append(TOGGLE)
            self.last_shaded = self.shaded

    def _paint_counter(self, updates):
        """Keep the count and game status in sync with the remaining pairs."""
        d, g = self.d, self.game
        count, status = len(g.solution) - len(g.history), g.status()
        last, label = self.counter or (None, None)
        if count != last:
            digits = str(count)
            previous = "" if last is None else str(last)
            # At 10 -> 9 or 9 -> 10 the digits shift to stay centered.
            # Otherwise we can refresh just the digits that changed.
            if previous and len(previous) != len(digits):
                d.fill_rect(60, 254, 88, 94, GROUND)
                add_region(updates, (60, 254, 88, 94))
            x = 60 if count >= 10 else 82
            for i, n in enumerate(digits):
                if len(previous) != len(digits) or previous[i] != n:
                    d.copy_bitmap(self.digits[int(n)], x, 254, 44, 94)
                    add_region(updates, (x, 254, 44, 94))
                x += 44
        if status != label:
            d.copy_bitmap(self.labels[MESSAGES.index(status)], 8, 352, 192, 44)
            add_region(updates, (8, 352, 192, 44))
        self.counter = (count, status)

    def _paint_buttons(self, updates, first):
        """Keep Hint feedback visible until a move becomes available again."""
        d = self.d
        if self.counter[1] != "No moves":
            self.no_moves_hint = False
        # Restoring the strip also erases the other button overlays. Reapply
        # any still in use, but refresh only the interiors that changed.
        restore = ((self.last_pending and not self.pending) or
                   (self.last_no_moves_hint and not self.no_moves_hint))
        if restore and not first:
            d.copy_bitmap(self.buttons, 772, 46, 164, 448)
        if self.no_moves_hint and (first or restore or not self.last_no_moves_hint):
            d.copy_bitmap(self.no_moves_label, *HINT_MESSAGE)
        if self.no_moves_hint != self.last_no_moves_hint:
            updates.append(HINT_MESSAGE)
            self.last_no_moves_hint = self.no_moves_hint
        if first or self.pending != self.last_pending:
            x, y, w, h = PROMPT
            if self.pending:
                confirm = self.prompts[1 + CONFIRM_ACTIONS.index(self.pending)]
                for i, name in enumerate(CONFIRM_ACTIONS):
                    label = self.prompts[0] if name == self.pending else confirm
                    d.copy_bitmap(label, x, y + BUTTON_STEP*i, w, h)
            updates.append((x, y, w, h + BUTTON_STEP))
            self.last_pending = self.pending
