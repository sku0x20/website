"""Renders the LinkedIn video for the Stopgap 4.1 observability post: raw frames piped into ffmpeg."""
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1080
S = 2  # supersampling factor
FPS = 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "stopgap-observability.mp4"

BG = (13, 17, 23)
FG = (230, 237, 243)
MUTED = (139, 148, 158)
PANEL = (22, 27, 34)
BORDER = (48, 54, 61)
TRACES = (88, 166, 255)
LOGS = (63, 185, 80)
METRICS = (210, 153, 34)
PROFILES = (247, 120, 186)
RED = (248, 81, 73)

SANS = "/System/Library/Fonts/SFNS.ttf"
MENLO = "/System/Library/Fonts/Menlo.ttc"
_fonts = {}


def font(size, bold=False, mono=False):
    key = (size, bold, mono)
    if key not in _fonts:
        if mono:
            _fonts[key] = ImageFont.truetype(MENLO, size * S, index=1 if bold else 0)
        else:
            _fonts[key] = ImageFont.truetype(SANS, size * S)
            _fonts[key].set_variation_by_name("Bold" if bold else "Regular")
    return _fonts[key]


def clamp(t):
    return max(0.0, min(1.0, t))


def ease(t):
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def prog(f, start, dur):
    return ease((f - start) / dur)


def mix(c, t, base):
    return tuple(int(b + (x - b) * clamp(t)) for x, b in zip(c, base))


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), BG)
        self.d = ImageDraw.Draw(self.img)
        self.base = BG

    def text(self, xy, s, size, color, alpha=1.0, bold=False, mono=False, anchor="la"):
        if alpha <= 0.01:
            return
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size, bold, mono), fill=mix(color, alpha, self.base), anchor=anchor)

    def text_width(self, s, size, bold=False, mono=False):
        return self.d.textlength(s, font=font(size, bold, mono)) / S

    def rect(self, box, color, alpha=1.0, radius=0, outline=None, width=0):
        x0, y0, x1, y1 = box
        if x1 <= x0 or y1 <= y0:
            return
        self.d.rounded_rectangle(
            (x0 * S, y0 * S, x1 * S, y1 * S), radius=radius * S, fill=mix(color, alpha, self.base),
            outline=mix(outline, alpha, self.base) if outline else None, width=width * S,
        )

    def line(self, a, b, color, alpha=1.0, width=4, t=1.0):
        if t <= 0:
            return
        end = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        self.d.line((a[0] * S, a[1] * S, end[0] * S, end[1] * S), fill=mix(color, alpha, self.base), width=width * S)

    def circle(self, c, r, color, alpha=1.0):
        self.d.ellipse(((c[0] - r) * S, (c[1] - r) * S, (c[0] + r) * S, (c[1] + r) * S), fill=mix(color, alpha, self.base))

    def frame(self):
        return self.img.resize((W, H), Image.LANCZOS).tobytes()


def fade(f, start, end, edge=8):
    """Opacity for a scene shown in [start, end): fades in and out over `edge` frames."""
    return min(prog(f, start, edge), 1 - prog(f, end - edge, edge))


# Scenes, as [start, end) frame ranges.
HOOK = (0, 84)
FLOW = (84, 204)
CARDS = (204, 404)
FOUGHT = (404, 494)
END = (494, 590)
TOTAL = END[1]


def scene_hook(c, f):
    a = fade(f, *HOOK)
    c.text((540, 400), "100ms → 80ms", 92, FG, a * prog(f, 0, 14), bold=True, anchor="mm")
    c.text((540, 520), "How did you measure that?", 54, TRACES, a * prog(f, 22, 14), anchor="mm")
    c.text((540, 640), "Observability in Stopgap 4.1", 34, MUTED, a * prog(f, 40, 14), anchor="mm")


LANES = [("Traces", TRACES, 330), ("Logs", LOGS, 460), ("Metrics", METRICS, 620), ("Profiles", PROFILES, 750)]


def scene_flow(c, f):
    s = FLOW[0]
    a = fade(f, *FLOW)
    c.text((540, 150), "One request. Four signals. One SDK.", 46, FG, a, bold=True, anchor="mm")

    split = (250, 540)
    dot_t = prog(f, s, 22)
    c.line((90, 540), split, MUTED, a * 0.6, 4, dot_t)
    c.circle((90 + (split[0] - 90) * dot_t, 540), 16, FG, a)
    c.text((90, 595), "1 request", 26, MUTED, a, anchor="lm")

    sdk = (720, 450, 1030, 630)
    for i, (name, color, y) in enumerate(LANES):
        t_out = prog(f, s + 22 + i * 5, 18)
        pill = (360, y - 34, 600, y + 34)
        c.line(split, (pill[0], y), color, a, 4, t_out)
        pa = a * prog(f, s + 32 + i * 5, 12)
        c.rect(pill, PANEL, pa, radius=34, outline=color, width=3)
        c.text(((pill[0] + pill[2]) / 2, y), name, 34, color, pa, bold=True, anchor="mm")
        c.line((pill[2], y), (sdk[0], 540), color, a, 4, prog(f, s + 52 + i * 5, 18))

    ba = a * prog(f, s + 70, 14)
    c.rect(sdk, PANEL, ba, radius=22, outline=FG, width=3)
    c.text((875, 520), "1 OpenTelemetry", 30, FG, ba, bold=True, anchor="mm")
    c.text((875, 565), "SDK", 30, FG, ba, bold=True, anchor="mm")
    c.text((540, 930), "Nothing builds its own.", 34, MUTED, a * prog(f, s + 82, 14), anchor="mm")


def card_frame(c, a, label, color, headline):
    c.rect((60, 60, 1020, 1020), PANEL, a, radius=36, outline=BORDER, width=2)
    c.base = mix(PANEL, a, BG)
    tw = c.text_width(label, 28, bold=True)
    c.rect((110, 110, 110 + tw + 48, 166), color, a * 0.18, radius=28)
    c.text((134, 138), label, 28, color, a, bold=True, anchor="lm")
    c.text((110, 250), headline, 48, FG, a, bold=True)


def card_traces(c, f, s, a):
    card_frame(c, a, "TRACES", TRACES, "Server → code → SQL → HTTP")
    rows = [("GET /notes", 0.0, 1.0), ("NoteService.create", 0.06, 0.86), ("INSERT notes", 0.12, 0.30),
            ("GET httpbin/delay/1", 0.46, 0.50)]
    left, right = 110, 970
    for i, (name, start, length) in enumerate(rows):
        y = 420 + i * 120
        t = prog(f, s + 8 + i * 6, 18)
        x0 = left + (right - left) * start
        x1 = x0 + (right - left) * length * t
        c.rect((x0, y, x1, y + 56), TRACES, a * (1 - i * 0.15), radius=10)
        c.text((x0 + 16, y + 28), name, 26, BG if t > 0.4 else TRACES, a * t, bold=True, mono=True, anchor="lm")
    c.text((110, 920), "One trace per request, end to end.", 32, MUTED, a)


def card_logs(c, f, s, a):
    card_frame(c, a, "LOGS", LOGS, "Every line knows its trace")
    lines = [("INFO  POST /notes -> 200 12ms", "4bf92f35"), ("INFO  note created id=0199b3", "4bf92f35"),
             ("INFO  GET httpbin -> 200 1003ms", "4bf92f35")]
    for i, (msg, trace) in enumerate(lines):
        y = 430 + i * 110
        t = prog(f, s + 6 + i * 8, 16)
        shown = msg[: int(len(msg) * t)]
        c.text((110, y), shown, 27, FG, a, mono=True)
        c.text((110, y + 42), f"trace_id={trace}…", 27, LOGS, a * prog(f, s + 18 + i * 8, 10), bold=True, mono=True)
    c.text((110, 920), "Open a span, see exactly its log lines.", 32, MUTED, a)


def card_metrics(c, f, s, a):
    card_frame(c, a, "METRICS", METRICS, "A spike links to its trace")
    heights = [90, 170, 260, 330, 240, 150, 110, 300]
    base, left, bw, gap = 840, 130, 82, 24
    for i, h in enumerate(heights):
        t = prog(f, s + 4 + i * 2, 16)
        x = left + i * (bw + gap)
        c.rect((x, base - h * t, x + bw, base), METRICS, a * (0.55 if i != 7 else 1.0), radius=8)
    ea = a * prog(f, s + 30, 10)
    ex, ey = left + 7 * (bw + gap) + bw / 2, base - 300 - 34
    c.circle((ex, ey), 16, FG, ea)
    c.rect((ex - 420, ey - 110, ex - 10, ey - 40), BG, ea, radius=14, outline=METRICS, width=2)
    c.text((ex - 215, ey - 75), "exemplar → trace 4bf9…", 26, FG, ea, mono=True, anchor="mm")
    c.text((110, 920), "Request duration, pool, JVM, business metrics.", 32, MUTED, a)


def card_profiles(c, f, s, a):
    card_frame(c, a, "PROFILES", PROFILES, "Slow request → flame graph")
    rows = [[("Thread.run", 0.0, 1.0)], [("WebServer.handle", 0.0, 1.0)],
            [("NoteEndpoint.create", 0.0, 0.62), ("Json.write", 0.64, 0.36)],
            [("PostgresStore.insert", 0.0, 0.44), ("Hikari", 0.46, 0.16), ("Utf8", 0.64, 0.2)],
            [("PgStatement", 0.0, 0.3), ("Socket.read", 0.32, 0.22)]]
    left, width, base, rh = 110, 860, 840, 68
    shades = [PROFILES, (240, 140, 120), (230, 170, 90), (225, 120, 150), (245, 160, 200)]
    for r, row in enumerate(rows):
        t = prog(f, s + 4 + r * 5, 14)
        y1 = base - r * (rh + 6)
        for name, start, length in row:
            x0 = left + width * start
            c.rect((x0, y1 - rh, x0 + width * length * t, y1), shades[r], a, radius=6)
            if t > 0.6:
                c.text((x0 + 12, y1 - rh / 2), name, 24, BG, a * t, bold=True, mono=True, anchor="lm")
    c.text((110, 920), "CPU, allocation and lock samples, per span.", 32, MUTED, a)


def scene_cards(c, f):
    cards = [card_traces, card_logs, card_metrics, card_profiles]
    per = (CARDS[1] - CARDS[0]) // len(cards)
    i = min((f - CARDS[0]) // per, len(cards) - 1)
    s = CARDS[0] + i * per
    cards[i](c, f, s, fade(f, s, s + per, 6))


def scene_fought(c, f):
    s = FOUGHT[0]
    a = fade(f, *FOUGHT)
    c.text((110, 200), "What fought back", 56, FG, a, bold=True)
    items = ["ms recorded into a seconds histogram", "access log written after the trace closed",
             "profiler named itself “javaspy”", "JVM is PID 1: 2nd heap dump skipped"]
    for i, item in enumerate(items):
        ia = a * prog(f, s + 10 + i * 9, 10)
        y = 380 + i * 130
        c.text((110, y), "×", 54, RED, ia, bold=True, anchor="lm")
        c.text((180, y), item, 38, FG, ia, anchor="lm")


def scene_end(c, f):
    s = END[0]
    a = 1 - prog(f, TOTAL - 10, 10)
    for i, (word, color) in enumerate([("4 signals.", FG), ("1 SDK.", TRACES), ("0 magic.", PROFILES)]):
        c.text((540, 300 + i * 120), word, 92, color, a * prog(f, s + i * 8, 12), bold=True, anchor="mm")
    ta = a * prog(f, s + 30, 12)
    c.text((540, 700), "Stopgap 4.1 · Kotlin on Oracle Helidon", 36, FG, ta, anchor="mm")
    c.text((540, 760), "OpenTelemetry → Tempo · Loki · Prometheus · Pyroscope", 30, MUTED, ta, anchor="mm")
    c.text((540, 900), "sku20.dev", 34, TRACES, ta, bold=True, anchor="mm")


def render(f):
    c = Canvas()
    for (start, end), scene in [(HOOK, scene_hook), (FLOW, scene_flow), (CARDS, scene_cards),
                                (FOUGHT, scene_fought), (END, scene_end)]:
        if start <= f < end:
            scene(c, f)
    return c.frame()


def main():
    if len(sys.argv) > 2:
        Image.frombytes("RGB", (W, H), render(int(sys.argv[2]))).save(OUT)
        return
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         "-preset", "slow", "-movflags", "+faststart", OUT],
        stdin=subprocess.PIPE,
    )
    for f in range(TOTAL):
        ff.stdin.write(render(f))
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
