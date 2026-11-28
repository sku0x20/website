"""Renders the LinkedIn infographic for the span-tagged profiles post: two carriers, two requests, swapped tags."""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stopgap-4-1-observability"))
from render import BG, BORDER, FG, LOGS, METRICS, MUTED, PANEL, RED, TRACES, W, H, Canvas  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "infographic.png"

X = TRACES
Y = METRICS
LANE_C1 = 395
LANE_C2 = 545
BAR_H = 44


def dashed(c, a, b, color, dash=12, gap=9, width=3):
    length = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    pos = 0.0
    while pos < length:
        end = min(pos + dash, length)
        p0 = (a[0] + (b[0] - a[0]) * pos / length, a[1] + (b[1] - a[1]) * pos / length)
        p1 = (a[0] + (b[0] - a[0]) * end / length, a[1] + (b[1] - a[1]) * end / length)
        c.line(p0, p1, color, 1.0, width)
        pos += dash + gap


def bar(c, lane, x0, x1, color, label):
    c.rect((x0, lane - BAR_H / 2, x1, lane + BAR_H / 2), PANEL, 1.0, radius=10, outline=color, width=3)
    if label:
        c.text(((x0 + x1) / 2, lane), label, 24, color, bold=True, anchor="mm")


def slot(c, lane, x0, x1, color):
    y = lane + BAR_H / 2 + 14
    c.rect((x0, y, x1, y + 10), color, 0.85, radius=5)


def samples(c, lane, x0, x1, color, step=38):
    y = lane - BAR_H / 2 - 16
    x = x0 + step / 2
    while x < x1:
        c.circle((x, y), 7, color)
        x += step


def main():
    c = Canvas()
    c.text((540, 92), "Which request burned the CPU?", 60, FG, bold=True, anchor="mm")
    c.text((540, 160), "Span-tagged profiles on virtual threads", 34, TRACES, anchor="mm")

    # Legend
    c.circle((262, 238), 7, MUTED)
    c.text((278, 238), "sample, colored by the tag it gets", 22, MUTED, anchor="lm")
    c.rect((640, 233, 680, 243), MUTED, 0.85, radius=5)
    c.text((692, 238), "carrier's tag slot", 22, MUTED, anchor="lm")

    # Lanes
    for lane, name in ((LANE_C1, "Carrier 1"), (LANE_C2, "Carrier 2")):
        c.text((70, lane - 12), name, 26, FG, bold=True, anchor="lm")
        c.text((70, lane + 20), "OS thread", 20, MUTED, anchor="lm")
        c.line((230, lane), (1020, lane), BORDER, 1.0, 2)

    # Carrier 1: X starts and tags it; later Y resumes here and inherits X's tag.
    bar(c, LANE_C1, 235, 345, X, "X")
    samples(c, LANE_C1, 235, 345, X)
    bar(c, LANE_C1, 470, 560, Y, "Y")
    samples(c, LANE_C1, 470, 560, X)
    slot(c, LANE_C1, 235, 560, X)

    # Carrier 2: Y starts and tags it; X resumes here and serializes under Y's tag.
    bar(c, LANE_C2, 360, 440, Y, "Y")
    samples(c, LANE_C2, 360, 440, Y)
    bar(c, LANE_C2, 580, 1015, X, "X serializes 870ms")
    samples(c, LANE_C2, 580, 1015, Y)
    slot(c, LANE_C2, 360, 1015, Y)

    # X waits on the database, then resumes on the other carrier.
    dashed(c, (345, LANE_C1 + 6), (580, LANE_C2 - 6), MUTED)
    c.text((560, 466), "X waits on the DB, resumes on carrier 2", 21, MUTED, anchor="lm")

    c.text((797, LANE_C2 + 72), "870ms of X's CPU, tagged Y", 26, RED, bold=True, anchor="mm")
    c.text((515, LANE_C1 - 72), "Y's work, tagged X", 22, RED, bold=True, anchor="mm")

    # Why
    left = (60, 690, 525, 880)
    right = (555, 690, 1020, 880)
    c.rect(left, PANEL, 1.0, radius=18, outline=LOGS, width=3)
    c.rect(right, PANEL, 1.0, radius=18, outline=RED, width=3)
    c.text((292, 735), "OpenTelemetry context", 28, LOGS, bold=True, anchor="mm")
    c.text((292, 790), "Java ThreadLocal", 24, FG, anchor="mm")
    c.text((292, 835), "moves with the virtual thread", 24, MUTED, anchor="mm")
    c.text((787, 735), "Profiler's tag slot", 28, RED, bold=True, anchor="mm")
    c.text((787, 790), "native, one per OS thread", 24, FG, anchor="mm")
    c.text((787, 835), "stays on the carrier", 24, MUTED, anchor="mm")

    c.text((540, 935), "Samples go missing, or land on the wrong request.", 30, FG, bold=True, anchor="mm")
    c.text((540, 978), "And the per-span view still looks precise.", 28, MUTED, anchor="mm")

    c.text((540, 1040), "sku20.dev · Kotlin on Oracle Helidon", 24, MUTED, anchor="mm")
    Image.frombytes("RGB", (W, H), c.frame()).save(OUT)


if __name__ == "__main__":
    main()
