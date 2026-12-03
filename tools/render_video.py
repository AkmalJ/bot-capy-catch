#!/usr/bin/env python3
"""Render the CAPY CATCH launch clip, frame by frame, with PIL + ffmpeg.

Scenes: (1) a human types ONE prompt, (2) the agent codes the game while a
checklist ticks off, (3) the finished game plays itself with the same rules
as game.html, (4) a call-to-action slate. The make.fun referral end card is
a separate press-pack file; build_video.sh scales it, types the referral
code into its field and appends it, so this file only renders scenes 1-4
plus the soundtrack that runs under the whole clip, card included.
"""
import math
import random
import struct
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent / "work"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

PROMPT = ("a capybara in a tiny rain hat catching falling oranges "
          "in a basket, dodge the anvils, combo streaks = fever mode")

INK = (24, 16, 44)
PANEL = (38, 26, 66)
PAPER = (247, 240, 255)
DIM = (168, 152, 205)
AMBER = (255, 179, 64)
GOLD = (255, 210, 62)
TEAL = (64, 224, 190)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def window(draw, title):
    draw.rectangle([70, 60, W - 70, H - 60], fill=PANEL)
    draw.rectangle([70, 60, W - 70, 118], fill=(28, 19, 50))
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = 104 + i * 34
        draw.ellipse([cx - 10, 79, cx + 10, 99], fill=col)
    draw.text((210, 74), title, font=font(MONO, 24), fill=DIM)


def scene_prompt(t):
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    window(d, "chat — you + your agent")
    d.text((110, 150), "YOU", font=font(BOLD, 22), fill=TEAL)
    chars = int(max(0.0, t - 0.6) * 26)
    shown = PROMPT[:chars]
    lines = wrap(d, shown, font(FONT, 31), 900) or [""]
    box_h = 44 + 40 * len(lines)
    d.rounded_rectangle([110, 186, 1090, 186 + box_h], 16, fill=(58, 40, 96))
    for i, line in enumerate(lines):
        d.text((136, 204 + i * 40), line, font=font(FONT, 31), fill=PAPER)
    if t < 5.4 and int(t * 2.4) % 2 == 0:
        last = lines[-1]
        cx = 140 + d.textlength(last, font=font(FONT, 31))
        cy = 204 + (len(lines) - 1) * 40
        d.rectangle([cx, cy + 4, cx + 4, cy + 36], fill=GOLD)
    if t > 5.2:
        d.text((110, 430), "AGENT", font=font(BOLD, 22), fill=AMBER)
        d.rounded_rectangle([110, 466, 880, 536], 16, fill=(58, 40, 96))
        d.text((136, 484), "On it. One file, no engine — watch this.",
               font=font(FONT, 29), fill=PAPER)
    d.text((110, 606), "one prompt in  →  one playable game out",
           font=font(BOLD, 26), fill=DIM)
    return img


CODE_LINES = [
    ("// CAPY CATCH — game.html, built live from the prompt", DIM),
    ("const capy = { x: 480, lives: 3 };", PAPER),
    ("function spawnDrop(now) {", PAPER),
    ("  const kind = roll() // orange, gold… or ANVIL", PAPER),
    ("  drops.push({ x, y: -30, vy: 170 + now * 6, kind });", PAPER),
    ("}", PAPER),
    ("function catchIt(d) {", PAPER),
    ("  combo += 1;", PAPER),
    ("  if (combo >= 5) fever = 4;   // FEVER x2", GOLD),
    ("  score += fever ? base * 2 : base;", PAPER),
    ("}", PAPER),
    ("anvil hits basket -> lives -= 1, combo = 0", (255, 120, 120)),
    ("draw(): sunset sky, capy + rain hat, basket, HUD", PAPER),
    ("requestAnimationFrame(frame)  // it plays!", TEAL),
]
TICKS = ["falling fruit physics", "capybara + rain-hat art",
         "anvil hazard + 3 lives", "combo & FEVER scoring",
         "HUD: score / combo / hearts", "chiptune soundtrack"]


def scene_coding(t):
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    window(d, "agent — game.html")
    shown = min(len(CODE_LINES), int((t - 0.3) * 2.6) + 1)
    for i in range(shown):
        text, col = CODE_LINES[i]
        d.text((104, 142 + i * 34), text, font=font(MONO, 23), fill=col)
    if int(t * 2.4) % 2 == 0 and shown < len(CODE_LINES):
        y = 142 + shown * 34
        d.rectangle([104, y + 4, 108, y + 28], fill=GOLD)
    d.rectangle([880, 132, 1174, 640], fill=(30, 21, 54))
    d.text((904, 148), "BUILD LIST", font=font(BOLD, 22), fill=AMBER)
    done = min(len(TICKS), int((t - 0.8) * 1.15))
    for i, label in enumerate(TICKS):
        y = 196 + i * 62
        mark, col = ("✓", TEAL) if i < done else ("·", DIM)
        d.text((904, y), mark, font=font(BOLD, 30), fill=col)
        for j, line in enumerate(wrap(d, label, font(FONT, 22), 218)):
            d.text((944, y + 4 + j * 26), line, font=font(FONT, 22),
                   fill=PAPER if i < done else DIM)
    pct = min(100, int(t / 12.0 * 100))
    d.rectangle([104, 640, 840, 664], outline=DIM, width=2)
    d.rectangle([106, 642, 106 + int(730 * pct / 100), 662], fill=TEAL)
    d.text((856, 636), f"{pct}%", font=font(BOLD, 24), fill=PAPER)
    return img


GROUND = H - 86


def make_sky():
    img = Image.new("RGB", (W, H))
    px = img.load()
    top, mid, low = (59, 29, 110), (138, 59, 120), (226, 112, 58)
    for y in range(GROUND):
        f = y / GROUND
        a, b, k = (top, mid, f * 2) if f < 0.5 else (mid, low, f * 2 - 1)
        row = tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
        for x in range(W):
            px[x, y] = row
    d = ImageDraw.Draw(img)
    d.ellipse([W - 240, 40, W - 120, 160], fill=GOLD)
    d.rectangle([0, GROUND, W, H], fill=(23, 63, 53))
    d.rectangle([0, GROUND, W, GROUND + 10], fill=(31, 87, 71))
    for i in range(46):  # grass ticks, fixed seed so frames never shimmer
        r = random.Random(9000 + i)
        x = r.randrange(W)
        d.line([x, GROUND + 16, x + 5, GROUND + 4], fill=(46, 120, 92), width=3)
    return img


SKY = make_sky()


class Drop:
    def __init__(self, x, vy, kind):
        self.x, self.y, self.vy, self.kind = x, -30.0, vy, kind


def scene_gameplay(sim, dt):
    sim["t"] += dt
    sim["spawn"] -= dt
    rng = sim["rng"]
    if sim["spawn"] <= 0:
        anvil_p = min(0.16 + sim["t"] * 0.004, 0.30)
        roll = rng.random()
        kind = "anvil" if roll < anvil_p else ("gold" if roll > 0.93 else "orange")
        sim["drops"].append(Drop(rng.uniform(40, W - 40),
                                 rng.uniform(175, 265) + sim["t"] * 7, kind))
        sim["spawn"] = 0.34
    # the agent-player: chase the lowest catchable fruit, flee anvils overhead
    target = None
    for dr in sim["drops"]:
        if dr.kind == "anvil" and abs(dr.x - sim["x"]) < 110 and dr.y > 240:
            target = dr.x - 190 if dr.x > sim["x"] else dr.x + 190
        elif dr.kind != "anvil" and (target is None or dr.y > sim.get("ty", -99)):
            target, sim["ty"] = dr.x, dr.y
    if target is not None:
        move = max(-560 * dt, min(560 * dt, target - sim["x"]))
        sim["x"] += move
    sim["x"] = max(60, min(W - 60, sim["x"]))
    sim["fever"] = max(0.0, sim["fever"] - dt)
    flash = None
    kept = []
    for dr in sim["drops"]:
        dr.y += dr.vy * dt
        in_basket = abs(dr.x - sim["x"]) < 68 and GROUND - 76 < dr.y < GROUND - 8
        if in_basket:
            if dr.kind == "anvil":
                sim["lives"] -= 1
                sim["combo"] = 0
                flash = "BONK! −1 ♥"
            else:
                sim["combo"] += 1
                if sim["combo"] >= 5:
                    sim["fever"] = 4.0
                base = 50 if dr.kind == "gold" else 10
                sim["score"] += base * 2 if sim["fever"] > 0 else base
                flash = f"+{base * 2 if sim['fever'] > 0 else base}"
            sim["flash"], sim["flash_t"] = flash, 0.55
            continue
        if dr.y <= GROUND + 10:
            kept.append(dr)
        elif dr.kind != "anvil":
            sim["combo"] = 0
    sim["drops"] = kept
    sim["flash_t"] = max(0.0, sim.get("flash_t", 0) - dt)

    img = SKY.copy()
    d = ImageDraw.Draw(img)
    for dr in sim["drops"]:
        if dr.kind == "anvil":
            d.rectangle([dr.x - 22, dr.y - 10, dr.x + 22, dr.y + 12], fill=(60, 65, 82))
            d.rectangle([dr.x - 9, dr.y - 22, dr.x + 9, dr.y - 10], fill=(60, 65, 82))
        else:
            col = GOLD if dr.kind == "gold" else (255, 140, 26)
            d.ellipse([dr.x - 19, dr.y - 19, dr.x + 19, dr.y + 19], fill=col)
            d.line([dr.x, dr.y - 18, dr.x + 12, dr.y - 27], fill=(46, 125, 50), width=4)
    x, y = sim["x"], GROUND
    d.ellipse([x - 58, y - 62, x + 58, y + 4], fill=(169, 116, 63))       # body
    d.ellipse([x + 16, y - 84, x + 76, y - 34], fill=(192, 139, 82))      # head
    d.ellipse([x + 48, y - 68, x + 56, y - 60], fill=(36, 20, 7))         # eye
    d.rectangle([x - 40, y - 78, x + 40, y - 70], fill=(138, 90, 43))    # basket rim
    d.polygon([(x - 36, y - 70), (x + 36, y - 70), (x + 26, y - 44),
               (x - 26, y - 44)], outline=(138, 90, 43))
    d.ellipse([x + 2, y - 104, x + 58, y - 92], fill=GOLD)                # rain hat
    d.rectangle([x + 14, y - 118, x + 46, y - 100], fill=GOLD)
    d.rectangle([16, 14, 560, 108], fill=(16, 8, 34))
    d.text((30, 26), f"SCORE {sim['score']}", font=font(BOLD, 34), fill=PAPER)
    d.text((30, 66), f"COMBO x{sim['combo']}", font=font(BOLD, 26), fill=TEAL)
    d.text((586, 26), "♥ " * max(0, sim["lives"]), font=font(BOLD, 34),
           fill=(255, 110, 130))
    if sim["fever"] > 0:
        d.text((W // 2 - 110, 22), "FEVER x2!", font=font(BOLD, 38), fill=GOLD)
    if sim.get("flash_t", 0) > 0:
        d.text((x - 34, y - 168), sim["flash"], font=font(BOLD, 32), fill=PAPER)
    d.text((30, H - 40), "CAPY CATCH — the finished game, playing itself",
           font=font(BOLD, 24), fill=(230, 220, 255))
    return img


def scene_cta(t):
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    d.text((90, 190), "Your turn.", font=font(BOLD, 84), fill=PAPER)
    d.text((90, 300), "Give your agent one prompt —", font=font(BOLD, 46), fill=AMBER)
    d.text((90, 362), "come build on make.fun", font=font(BOLD, 46), fill=TEAL)
    d.text((90, 470), "What game should it build next?  Reply and tell us.",
           font=font(FONT, 32), fill=DIM)
    return img


def soundtrack(path, seconds=55.0):
    """A bright square-wave loop: melody + bass, stereo, gentle fade out."""
    rate = 22050
    notes = [523, 659, 784, 659, 587, 784, 880, 784,
             523, 659, 784, 1047, 880, 784, 659, 587]
    bass = [131, 165, 196, 165]
    frames = []
    total = int(rate * seconds)
    beat = rate // 2
    for i in range(total):
        step = (i // beat) % len(notes)
        ph = (i % beat) / beat
        mel = 0.20 if (ph * 2) % 1 < 0.5 else -0.20
        mel *= max(0.0, 1.0 - ph * 0.55)
        b = bass[(i // (beat * 4)) % len(bass)]
        bass_v = 0.13 * math.sin(2 * math.pi * b * i / rate)
        fade = min(1.0, (total - i) / (rate * 2.5)) if i > total - rate * 3 else 1.0
        left = int(32767 * max(-1, min(1, (mel + bass_v) * fade)))
        right = int(32767 * max(-1, min(1, (mel * 0.8 + bass_v * 1.1) * fade)))
        frames.append(struct.pack("<hh", left, right))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    video_only = OUT / "clip-nocard.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
           str(video_only)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    sim = {"x": W / 2, "drops": [], "score": 0, "combo": 0, "lives": 3,
           "fever": 0.0, "spawn": 0.0, "t": 0.0, "rng": random.Random(20261202),
           "flash": "", "flash_t": 0.0}
    plan = [(6.5, lambda t: scene_prompt(t)),
            (12.5, lambda t: scene_coding(t)),
            (30.0, lambda t: scene_gameplay(sim, 1 / FPS)),
            (3.0, lambda t: scene_cta(t))]
    for seconds, draw in plan:
        for f in range(int(seconds * FPS)):
            proc.stdin.write(draw(f / FPS).tobytes())
    proc.stdin.close()
    proc.wait()
    soundtrack(OUT / "soundtrack.wav")
    print("wrote", video_only, "and", OUT / "soundtrack.wav")


if __name__ == "__main__":
    sys.exit(main())
