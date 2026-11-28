"""PIL style for LinkedIn images and videos: palette, fonts and a supersampled Canvas."""
import subprocess

from PIL import Image, ImageDraw, ImageFont

W = H = 1080
S = 2  # supersampling factor
FPS = 30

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


def write_mp4(render, total, out):
    """render(frame) -> raw RGB bytes; frames piped straight into ffmpeg."""
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         "-preset", "slow", "-movflags", "+faststart", out],
        stdin=subprocess.PIPE,
    )
    for f in range(total):
        ff.stdin.write(render(f))
    ff.stdin.close()
    ff.wait()
