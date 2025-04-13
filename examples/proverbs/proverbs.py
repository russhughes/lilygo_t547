"""
proverbs.py - Displays what I hope are chinese proverbs in simplified chinese to test UTF-8
    font support.
"""

import utime
import t547
import proverbs_font as font


def main():

    proverbs = [
        "万事起头难",
        "熟能生巧",
        "冰冻三尺，非一日之寒",
        "三个臭皮匠，胜过诸葛亮",
        "今日事，今日毕",
        "师父领进门，修行在个人",
        "一口吃不成胖子",
        "欲速则不达",
        "百闻不如一见",
        "不入虎穴，焉得虎子"]

    # initialize display
    display = t547.T547()
    display.init(display.LUT_64K | display.FEED_QUEUE_32)
    display.power(True)

    line_height = font.HEIGHT+8
    half_width = display.width() // 2
    half_height = display.height() // 2

    while True:
        for proverb in proverbs:
            proverb_lines = proverb.split('，')
            half_lines_height = len(proverb_lines) * line_height // 2
            display.clear()
            for count, proverb_line in enumerate(proverb_lines):
                half_length = display.write_len(font, proverb_line) // 2

                display.write(
                    font,
                    proverb_line,
                    half_width - half_length,
                    half_height - half_lines_height + count * line_height)

            # pause to slow down scrolling
            display.show(display.MODE_GL16)
            utime.sleep(5)


main()
