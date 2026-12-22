"""LilyGO T5 4.7 entry point. Run with the command in README.md."""
import sys
import time
import t547
from machine import ADC, Pin, SoftI2C
from l58_touch import L58Touch

ROOT = "/mahjong"
if ROOT not in sys.path and sys.path[0] != ".frozen":
    sys.path.insert(0, ROOT)
from screen import Screen, origin, bounds, button_center, USB_POWER
from tiles import W, H
from game import LAYOUTS
from saves import Saves


# Approximate voltage bands for a single cell, in millivolts. These are
# display thresholds, not a measurement of remaining capacity.
BAR_THRESHOLDS = (3500, 3650, 3750, 3900, 4050)


def battery_level(mv, previous=None):
    """Keep the last bar count until the reading crosses a 30 mV margin."""
    # This is a supply-voltage heuristic, not a charging status signal.
    if mv > 4300:
        return USB_POWER
    if mv < 2800:
        return None
    if previous == USB_POWER:
        previous = None
    bars = 0
    for i, threshold in enumerate(BAR_THRESHOLDS):
        if previous is not None:
            threshold += -30 if i < previous else 30
        if mv >= threshold:
            bars += 1
    return bars


def read_battery(adc, previous=None, trace=False):
    """Read the original ESP32 T5 4.7 divider while panel power is on."""
    try:
        # Average eight calibrated ADC samples and undo the 2:1 divider.
        mv = sum(adc.read_uv() for _ in range(8)) * 2 // 8000
    except (OSError, ValueError, AttributeError):
        return None
    level = battery_level(mv, previous)
    if trace:
        print("Supply mV", mv, "indicator", level)
    return level


def refresh(d, regions, batched=False):
    """Send changed rectangles with the non-flashing grayscale waveform.

    Return elapsed milliseconds for the whole update, or None when idle.
    The first powered update may flash to establish a white baseline.
    """
    if not regions:
        return None
    start = time.ticks_ms()
    if batched and len(regions) > 1 and hasattr(d, "show_regions"):
        # A match can change two distant tiles and the counter. Drive all
        # three in one waveform sequence without pulsing the gaps.
        result = d.show_regions(regions)
    else:
        # Ordinary single updates and compatibility with earlier firmware.
        for rect in regions:
            result = d.show(d.MODE_GL16, *rect)
            if result:
                break
    if result:
        raise RuntimeError("display update failed", result)
    return time.ticks_diff(time.ticks_ms(), start)


def taps(touch, idle):
    """Yield one landscape coordinate per single-finger release."""
    # L58 reports repeated presses and one release. Wait for that release
    # before entering a blocking show(), regardless of the finger ID.
    last_check = time.ticks_ms()
    while True:
        count = touch.scan_point()
        if not count and time.ticks_diff(time.ticks_ms(), last_check) >= 60000:
            idle()
            last_check = time.ticks_ms()
        for _ in range(count):
            # Drain all reports, including multi-touch samples. L58Touch
            # returns (finger ID, x, y, weight, status). Zero means release.
            point = touch.get_point()
            if count == 1 and point[4] == 0:
                # On this panel raw y increases upward. The framebuffer
                # starts at the top, with valid rows numbered 0 through 539.
                yield point[1], 539 - point[2]
        time.sleep_ms(15)


def update(screen, x, y, batched=False, combined=False, trace=False):
    """Handle one tap and refresh each changed region once."""
    if trace:
        start = time.ticks_ms()
    regions = screen.tap(x, y)
    if combined and regions:
        regions = [bounds(regions)]
    elapsed = refresh(screen.d, regions, batched)
    if trace:
        total = time.ticks_diff(time.ticks_ms(), start)
        print("Tap", x, y, "total ms", total, "show ms", elapsed or 0, regions)
    return elapsed


def demo(screen, batched=False, combined=False, trace=False):
    """Exercise all layouts on the device through the same hit tests as touch."""
    def tap(x, y):
        return update(screen, x, y, batched, combined, trace)

    def tap_tile(i):
        x, y = origin(screen.game.board.positions[i])
        return tap(x + W//2, y + H//2)

    # A confirmation always appears on the other lower button.
    restart = button_center("Restart")
    new_deal = button_center("New Deal")
    for index in range(len(LAYOUTS)):
        g = screen.game
        times = []
        if index:
            tap(*new_deal)
            tap(*restart)
        for step, pair in enumerate(g.solution):
            for i in pair:
                times.append(tap_tile(i))
            if step == 0:
                tap(*button_center("Undo"))
                assert not g.history
                tap(*button_center("Hint"))
                assert g.hint
                tap(*restart)
                tap(*new_deal)
                assert not g.hint
                for i in pair:
                    tap_tile(i)
        assert not g.mask
        print("Layout", index, "cleared. Average show ms (select, match):",
              sum(times[::2])//len(g.solution), sum(times[1::2])//len(g.solution))


def run(autoplay=False, trace=False, combined=False, batched=False, ui=None):
    """Run a scripted demo or poll the L58 until interrupted.

    In interactive mode trace logs coordinates and update times. Set
    combined=True for one bounding rectangle or batched=True to try
    experimental masked updates on firmware with show_regions().
    """
    touch = L58Touch(SoftI2C(scl=Pin(14), sda=Pin(15)), 0x5a)
    d = t547.T547()
    d.init()
    try:
        # A frozen image supplies the same bitmap stream directly from flash.
        if ui is None:
            assets = open(ROOT+"/ui.bin", "rb")
        else:
            from io import BytesIO
            assets = BytesIO(ui)
        with assets as data:
            screen = Screen(d, data, saves=None if autoplay else Saves(ROOT))
        d.power(True)
        adc = ADC(Pin(36), atten=ADC.ATTN_11DB)
        time.sleep_ms(10)
        screen.battery = read_battery(adc, trace=trace)
        refresh(d, screen.paint())
        if autoplay:
            demo(screen, batched, combined, trace)
            return
        def check_battery():
            level = read_battery(adc, screen.battery, trace)
            refresh(d, screen.paint_battery(level))

        for x, y in taps(touch, check_battery):
            update(screen, x, y, batched, combined, trace)
    finally:
        # Release panel power and driver resources even after Ctrl-C.
        d.deinit()
