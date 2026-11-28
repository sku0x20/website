"""Renders the LinkedIn video thumbnail: the hook over the one-SDK diagram, in the video's style."""
import sys

from PIL import Image

from render import BG, FG, MUTED, PANEL, TRACES, W, H, LANES, Canvas

OUT = sys.argv[1] if len(sys.argv) > 1 else "thumbnail.png"


def main():
    c = Canvas()
    c.text((540, 130), "100ms → 80ms?", 96, FG, bold=True, anchor="mm")
    c.text((540, 235), "How did you measure that?", 50, TRACES, anchor="mm")

    # The flow scene's diagram, fully drawn, shifted down under the hook.
    dy = 90
    split = (250, 540 + dy)
    c.line((90, 540 + dy), split, MUTED, 0.6, 4)
    c.circle((90, 540 + dy), 16, FG)
    c.text((90, 595 + dy), "1 request", 26, MUTED, anchor="lm")
    sdk = (720, 450 + dy, 1030, 630 + dy)
    for name, color, y in LANES:
        y += dy
        pill = (360, y - 34, 600, y + 34)
        c.line(split, (pill[0], y), color, 1.0, 4)
        c.line((pill[2], y), (sdk[0], 540 + dy), color, 1.0, 4)
        c.rect(pill, PANEL, 1.0, radius=34, outline=color, width=3)
        c.text(((pill[0] + pill[2]) / 2, y), name, 34, color, bold=True, anchor="mm")
    c.rect(sdk, PANEL, 1.0, radius=22, outline=FG, width=3)
    c.text((875, 520 + dy), "1 OpenTelemetry", 30, FG, bold=True, anchor="mm")
    c.text((875, 565 + dy), "SDK", 30, FG, bold=True, anchor="mm")

    c.text((540, 1010), "Stopgap 4.1 · Kotlin on Oracle Helidon · sku20.dev", 30, MUTED, anchor="mm")
    Image.frombytes("RGB", (W, H), c.frame()).save(OUT)


if __name__ == "__main__":
    main()
