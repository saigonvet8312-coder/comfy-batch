"""Phan tich dong prompt, dat ten file va danh sach phong cach."""
import re

# Chinh noi dung phong cach o day neu muon. Phong cach duoc dat o DAU prompt.
STYLES = {
    "Không thêm": "",
    "Thủy mặc Sumi-e": (
        "sumi-e ink wash painting, traditional East Asian brush strokes, black ink on rice paper, "
        "flowing gradients, minimalist composition, generous negative space, "
        "subtle red seal accents, soft grey tones"
    ),
    "Vũ trụ neon": (
        "neon cosmic style, vivid magenta cyan and violet neon glow, starfield and nebula backdrop, "
        "synthwave sci-fi, luminous light trails, glowing particles, high contrast against deep space black"
    ),
    "Grimdark sử thi": (
        "epic grimdark style, dark gothic sci-fi fantasy, painterly cinematic digital painting, "
        "hyper-detailed battered metal and ornate armor, volumetric smoke and haze, deep shadows, "
        "dramatic rim lighting, burnt orange and red against near-black, gold-bronze accents"
    ),
}

_NUM = re.compile(r"^\s*(\d+)[\.\)]\s*")
_TIME = re.compile(r"^\s*\[\s*(\d+):(\d{1,2})(?:\.(\d+))?\s*-\s*(\d+):(\d{1,2})(?:\.(\d+))?\s*\]\s*")


def _fmt(minute, sec, frac):
    """phut_giay_phan-tram-giay, khong dem so 0: 00:02.120 -> 0_2_12"""
    cs = int((frac or "0").ljust(3, "0")[:3]) // 10
    return f"{int(minute)}_{int(sec)}_{cs}"


def parse_line(line):
    """-> (so_thu_tu hoac None, bat_dau hoac None, ket_thuc hoac None, noi_dung)"""
    num = None
    m = _NUM.match(line)
    if m:
        num = int(m.group(1))
        line = line[m.end():]
    t0 = t1 = None
    m = _TIME.match(line)
    if m:
        t0 = _fmt(*m.group(1, 2, 3))
        t1 = _fmt(*m.group(4, 5, 6))
        line = line[m.end():]
    return num, t0, t1, line.strip()


def safe_project(name):
    return re.sub(r"[^A-Za-z0-9_-]", "", (name or "").strip()) or "P"


def build_name(project, idx, t0, t1):
    base = f"{project}{idx:03d}"
    if t0 and t1:
        base += f"-{t0}-{t1}"
    return base + ".png"
