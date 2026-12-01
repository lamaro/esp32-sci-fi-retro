"""Escena "pet": el personaje (alien, humano o carita), sus expresiones y su globo.

Va en un archivo aparte de display_ui para que la placa compile cada uno por
separado: juntos no entran en la memoria libre del ESP32.
"""
import math

WIDTH = HEIGHT = 128
STRIP_ROWS = 8
BLACK, PINK, YELLOW, WHITE = 0x0000, 0xF986, 0xFFE0, 0xFFFF
DARK, RED, GRAY, SLATE, SKY = 0x10A3, 0xF800, 0x8410, 0x4208, 0x3D9F

# Mascota: expresiones que entiende la escena "pet".
PET_FACES = ("neutral", "happy", "sad", "sleepy", "surprised", "angry", "love", "thinking")
PET_SAY_MAX = 40            # dos renglones de 20 letras
PET_SKINS = ("alien", "human", "face")
PET_SKIN = "alien"          # el que aparece al elegir la escena
EYE, BUBBLE = 0x573F, 0xEF7D


def rgb(r, g, b):
    return ((r & 248) << 8) | ((g & 252) << 3) | (b >> 3)


# Personajes pixel art de 12 x 18, dibujados a escala 3 (36 x 54 px).
# Cada letra es un color de "pal"; "." es transparente. La cara (ojos, boca,
# cejas) y los brazos se dibujan aparte según la expresión.
SPRITES = {
    "human": {
        "rows": (
            "....HHHH....", "..HHHHHHHH..", ".HHHHHHHHHH.", ".HHSSSSSSHH.",
            ".HSSSSSSSSH.", ".HSSSSSSSSH.", ".HSSSSSSSSH.", "..SSSSSSSS..",
            "...SSSSSS...", ".....SS.....", "...TTTTTT...", "...TTTTTT...",
            "...TTTTTT...", "...TTTTTT...", "...LLLLLL...", "...LL..LL...",
            "...LL..LL...", "..BBB..BBB..",
        ),
        "step": ("...LL..LL...", "..LL....LL..", ".BBB....BBB."),
        "pal": {"H": rgb(120, 70, 40), "S": rgb(240, 190, 150), "T": rgb(230, 90, 60),
                "L": rgb(60, 90, 170), "B": rgb(150, 150, 160), "A": rgb(180, 60, 40)},
        "eyes": ((4, 5, 1, 2), (7, 5, 1, 2)), "mouth": (5, 7), "cheeks": ((3, 7), (8, 7)),
        "shoulder": 10, "arm": "A", "hand": "S",
        "ink": rgb(40, 25, 30), "lips": rgb(170, 50, 60),
    },
    "alien": {
        "rows": (
            "..Y......Y..", "...G....G...", "...GGGGGG...", "..GGGGGGGG..",
            ".GGGGGGGGGG.", ".GGGGGGGGGG.", ".GGGGGGGGGG.", ".GGGGGGGGGG.",
            "..GGGGGGGG..", "...GGGGGG...", ".....GG.....", "...VVVVVV...",
            "...VVVVVV...", "...VVVVVV...", "...VVVVVV...", "...GG..GG...",
            "...GG..GG...", "..DDD..DDD..",
        ),
        "step": ("...GG..GG...", "..GG....GG..", ".DDD....DDD."),
        "pal": {"G": rgb(110, 220, 90), "Y": rgb(255, 220, 60), "V": rgb(130, 90, 210),
                "D": rgb(60, 150, 60), "W": rgb(95, 60, 165)},
        "eyes": ((2, 5, 3, 2), (7, 5, 3, 2)), "mouth": (5, 8), "cheeks": ((2, 7), (9, 7)),
        "shoulder": 11, "arm": "W", "hand": "G",
        "ink": rgb(10, 20, 10), "lips": rgb(30, 70, 30),
    },
}
STARS = ((14, 44), (40, 58), (102, 50), (120, 70), (70, 40), (26, 84), (112, 92))
GRASS, SOIL, PEBBLE = rgb(40, 90, 70), rgb(10, 24, 20), rgb(30, 70, 55)
PET_SCALE = 3
PET_GROUND = 117            # fila donde apoyan los pies
PHASED = ("happy", "sad", "sleepy", "love", "angry", "thinking")
WALKERS = ("neutral", "happy")  # estas caras pasean por la pantalla si no hablan


def sprite_runs(rows, pal):
    """Cada fila como tramos (x, largo, color) para dibujarla con pocos rect."""
    out = []
    for row in rows:
        runs, x = [], 0
        while x < len(row):
            ch = row[x]
            n = 1
            while x + n < len(row) and row[x + n] == ch:
                n += 1
            if ch != ".":
                runs.append((x, n, pal[ch]))
            x += n
        out.append(runs)
    return out


for _sk in SPRITES.values():
    _sk["runs"] = sprite_runs(_sk["rows"], _sk["pal"])
    _sk["runs_step"] = sprite_runs(_sk["rows"][:15] + _sk["step"], _sk["pal"])


# ------------------------------------------------------------ mascota
def rrect(d, cx, cy, w, h, r, color):
    """Rectángulo de esquinas redondas centrado en (cx, cy)."""
    r = min(r, w // 2, h // 2)
    top = cy - h // 2
    for yy in range(max(d.y0, top), min(d.y0 + STRIP_ROWS, top + h)):
        ry = yy - top
        dy = r - ry if ry < r else ry - (h - r - 1) if ry >= h - r else 0
        inset = r - int(math.sqrt(r * r - dy * dy)) if dy > 0 else 0
        d.rect(cx - w // 2 + inset, yy, w - inset * 2, 1, color)

def arc(d, cx, cy, r, t, color, upper):
    """Media corona de grosor t: la mitad de arriba (^) o la de abajo (u)."""
    a, b = (cy - r, cy + 1) if upper else (cy, cy + r + 1)
    inner = r - t
    for yy in range(max(d.y0, a), min(d.y0 + STRIP_ROWS, b)):
        dy = yy - cy
        out = int(math.sqrt(r * r - dy * dy))
        if dy * dy >= inner * inner:
            d.rect(cx - out, yy, out * 2 + 1, 1, color)
        else:
            inn = int(math.sqrt(inner * inner - dy * dy))
            d.rect(cx - out, yy, out - inn, 1, color)
            d.rect(cx + inn + 1, yy, out - inn, 1, color)

def line(d, x0, y0, x1, y1, t, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    if max(y0, y1) + t < d.y0 or min(y0, y1) >= d.y0 + STRIP_ROWS:
        return
    for i in range(steps + 1):
        d.rect(x0 + (x1 - x0) * i // steps, y0 + (y1 - y0) * i // steps, t, t, color)

def heart(d, cx, cy, s, color):
    d.circle(cx - s, cy - s // 2, s, color)
    d.circle(cx + s, cy - s // 2, s, color)
    for i in range(s * 2 + 1):
        hw = (s * 2) * (s * 2 - i) // (s * 2)
        d.rect(cx - hw, cy + i - 1, hw * 2 + 1, 1, color)

def pet_pose_at(d, now):
    """(parpadea, respiración 0/1, fase 0-2, x del personaje, paso 0/1) según la hora."""
    blink = d.pet_face in ("neutral", "sad", "surprised", "angry", "thinking") and now % 3700 < 140
    bob = (now // 1200) % 2
    # Solo estas caras animan algo con la fase; en las demás no debe forzar redibujos.
    phase = (now // 700) % 3 if d.pet_face in PHASED else 0
    x, step = 46, 0
    if walking(d):
        # Camina a la derecha, descansa, vuelve y descansa: un ciclo de 32 s.
        # Un paso (3 px, un píxel del sprite) cada 400 ms: más rápido no deja
        # tiempo al Wi-Fi.
        t = (now // 400) % 80
        if t < 27:
            x, step = 10 + t * 3, t % 2
        elif t < 40:
            x = 88
        elif t < 67:
            x, step = 88 - (t - 40) * 3, t % 2
        else:
            x = 10
        if step:
            bob = 1
        elif t < 27 or 40 <= t < 67:
            bob = 0
    return (blink, bob, phase, x, step)

def walking(d):
    return d.pet_skin != "face" and d.pet_face in WALKERS and not d.pet_say


def anim_rows(d):
    """Filas a redibujar cuando cambia la pose (sin el globo ni el suelo)."""
    if d.pet_skin == "face":
        return 0, 92 if d.pet_say else HEIGHT
    if walking(d):
        return PET_GROUND - 18 * PET_SCALE - 3, PET_GROUND
    return (36 if d.pet_say else 24), PET_GROUND


def draw_pet(d):
    if d.pet_skin == "face":
        draw_pet_face(d)
    else:
        draw_pet_body(d)

def draw_bubble_top(d, tail_x):
    lines = d.pet_say
    h = 18 if len(lines) == 1 else 28
    rrect(d, 64, 2 + h // 2, 124, h, 6, BUBBLE)
    for i in range(5):                      # colita hacia abajo, al personaje
        d.rect(tail_x - 4 + i, 2 + h + i, 9 - i * 2, 1, BUBBLE)
    for i, ln in enumerate(lines):
        d.text57(64 - len(ln) * 3, 8 + i * 10, ln, d.t_bubble)

def draw_pet_body(d):
    sk = SPRITES[d.pet_skin]
    face = d.pet_face
    blink, bob, phase, x0, step = d.pet_pose
    s = PET_SCALE
    y0 = PET_GROUND - len(sk["rows"]) * s + bob
    if face == "sad":
        y0 += 1
    top = d.y0
    bot = top + STRIP_ROWS
    d.rect(0, 0, WIDTH, HEIGHT, BLACK)
    for sx, sy in STARS:
        if top <= sy < bot:
            d.pixel(sx, sy, SLATE)
    if bot > PET_GROUND:
        d.rect(0, PET_GROUND, WIDTH, 1, GRASS)
        d.rect(0, PET_GROUND + 1, WIDTH, HEIGHT - PET_GROUND - 1, SOIL)
        for gx in range(5, WIDTH, 17):
            d.pixel(gx, PET_GROUND + 4 + gx % 3 * 2, PEBBLE)
    if d.pet_say and top < 36:
        draw_bubble_top(d, x0 + 18)
    # Lo que sigue solo existe entre el adorno más alto y los pies.
    if bot <= y0 - 32 or top >= PET_GROUND:
        return
    pal = sk["pal"]

    def px(cx, cy, color):
        d.rect(x0 + cx * s, y0 + cy * s, s, s, color)

    # cuerpo, solo las filas que caen en esta franja
    runs = sk["runs_step" if step else "runs"]
    r0 = max(0, (top - y0) // s)
    r1 = min(len(runs), (top + STRIP_ROWS - y0) // s + 1)
    for r in range(r0, r1):
        for cx, n, color in runs[r]:
            d.rect(x0 + cx * s, y0 + r * s, n * s, s, color)

    # brazos
    sh, arm, hand = sk["shoulder"], pal[sk["arm"]], pal[sk["hand"]]
    arms_here = bot > y0 + (sh - 3) * s and top < y0 + (sh + 4) * s
    up_l = up_r = face == "surprised"
    if face == "happy":
        up_l, up_r = phase == 0, phase == 1
    for side, up in ((0, up_l), (1, up_r)) if arms_here else ():
        ax, ox, ex2 = (2, 1, 0) if side == 0 else (9, 10, 11)
        if up:     # brazo abierto hacia afuera, lejos de la cara
            px(ax, sh, arm); px(ox, sh - 1, arm); px(ex2, sh - 2, arm); px(ex2, sh - 3, hand)
        else:
            px(ax, sh, arm); px(ax, sh + 1, arm); px(ax, sh + 2, arm); px(ax, sh + 3, hand)

    # cara (de las cejas a la boca)
    ink, lips = sk["ink"], sk["lips"]
    mx, my = sk["mouth"]
    ey0 = sk["eyes"][0][1]
    face_here = bot > y0 + (ey0 - 2) * s and top < y0 + (my + 3) * s
    for i, (ex, ey, w, h) in enumerate(sk["eyes"] if face_here else ()):
        left = i == 0
        if face in ("happy", "love") and not (face == "love" and w >= 3):
            # ojos cerrados de felicidad: ^ ^
            px(ex - 1 if left else ex + w, ey + 1, ink)
            for k in range(w):
                px(ex + k, ey, ink)
            if w > 1:
                px(ex + w if left else ex - 1, ey + 1, ink)
        elif face == "love":
            for cx, cy in ((0, 0), (2, 0), (0, 1), (1, 1), (2, 1)):
                px(ex + cx, ey + cy, RED)
            px(ex + 1, ey + 2, RED)
        elif face == "sleepy" or blink:
            for k in range(w):
                px(ex + k, ey + h - 1, ink)
            if w == 1:
                px(ex - 1 if left else ex + 1, ey + h - 1, ink)
        elif face == "thinking":
            for k in range(w):
                px(ex + k, ey, ink)
        else:
            for k in range(w):
                for j in range(h):
                    px(ex + k, ey + j, ink)
            if w >= 3:
                px(ex, ey, WHITE)
        # cejas: enojado (bajan hacia el centro), triste (suben), sorprendido (altas)
        if face in ("angry", "sad"):
            color = RED if face == "angry" else ink
            for k in range(w + 1):
                dy = (k * 2) // (w + 1)
                bx = ex - 1 + k if left else ex + w - k
                px(bx, ey - 2 + dy if face == "angry" else ey - 1 - dy, color)
        elif face == "surprised":
            for k in range(w):
                px(ex + k, ey - 2, ink)
    if face in ("happy", "love") and face_here:
        for cx, cy in sk["cheeks"]:
            px(cx, cy, PINK)
    if not face_here:
        shape = ()
    elif face in ("happy", "love"):
        shape = ((-1, 0), (0, 1), (1, 1), (2, 0))
    elif face in ("sad", "angry"):
        shape = ((-1, 1), (0, 0), (1, 0), (2, 1))
    elif face == "surprised":
        shape = ((0, 0), (1, 0), (0, 1), (1, 1))
    elif face == "thinking":
        shape = ((1, 0), (2, 0))
    else:
        shape = ((0, 0), (1, 0))
    for cx, cy in shape:
        px(mx + cx, my + cy, lips if face == "surprised" else ink)
    if walking(d):
        return                      # al pasear no hay adornos alrededor

    # lo que flota alrededor
    hx, hy = x0 + 18, y0            # centro y tope de la cabeza
    if face == "sad" and phase:
        ex, ey, w, h = sk["eyes"][0]
        px(ex, ey + h + phase - 1, SKY)
    elif face == "sleepy":
        d.text(hx + 14, hy - 6 - phase * 4, "Z", SKY, 2)
        d.text(hx + 24, hy - 14 - phase * 4, "Z", SKY, 1)
    elif face == "surprised":
        d.text(hx + 18, hy - 4, "!", YELLOW, 2)
    elif face == "love":
        heart(d, hx - 14, hy - 6 - phase * 3, 2, PINK)
        heart(d, hx + 16, hy - 12 + phase * 2, 3, RED)
    elif face == "angry":
        for i in range(2):
            r = 2 + (phase + i) % 3
            d.circle(hx - 12 + i * 24, hy - 4 - (phase + i) % 3 * 3, r, GRAY)
    elif face == "thinking":
        for i in range(phase + 1):
            d.circle(hx + 14 + i * 7, hy - 4 - i * 4, 1 + i, SKY)

def draw_pet_face(d):
    face = d.pet_face
    blink, bob, phase = d.pet_pose[:3]
    talk = bool(d.pet_say)
    cy = (40 if talk else 50) + bob         # centro de los ojos
    my = cy + 30                            # centro de la boca
    d.rect(0, 0, WIDTH, HEIGHT, BLACK)
    lx, rx = 40, 88
    if face == "happy":
        for x in (lx, rx):
            arc(d, x, cy + 6, 12, 5, EYE, True)
        d.circle(20, cy + 14, 5, PINK); d.circle(108, cy + 14, 5, PINK)
        arc(d, 64, my - 8, 14, 4, EYE, False)
    elif face == "love":
        for x in (lx, rx):
            heart(d, x, cy - 2, 7 if phase else 6, PINK)
        arc(d, 64, my - 6, 11, 4, EYE, False)
    elif face == "sleepy":
        for x in (lx, rx):
            arc(d, x, cy - 2, 11, 3, EYE, False)
        d.circle(64, my, 4, EYE); d.circle(64, my, 2, BLACK)
        zy = 20 - phase * 4 if not talk else 14 - phase * 3
        d.text(98, zy, "Z", SKY, 2)
        d.text(114, zy - 8, "Z", SKY, 1)
    else:
        w, h = (26, 32) if face == "surprised" else (22, 26)
        dx, dy = (5, -5) if face == "thinking" else (0, 0)
        if face == "sad":
            h, dy = 22, 3
        if face == "angry":
            h, dy = 22, 3
        if blink:
            h = 4
        for x in (lx, rx):
            rrect(d, x + dx, cy + dy, w, h, 8, EYE)
        if face == "sad":
            line(d, 26, cy - 10, 50, cy - 17, 3, EYE)
            line(d, 78, cy - 17, 102, cy - 10, 3, EYE)
            arc(d, 64, my + 10, 12, 4, EYE, True)
            d.circle(30, cy + 20, 3, SKY); d.rect(29, cy + 15, 3, 3, SKY)
        elif face == "angry":
            # párpado cortado en diagonal y ceño rojo
            line(d, 24, cy - 16, 54, cy - 4, 9, BLACK)
            line(d, 74, cy - 4, 104, cy - 16, 9, BLACK)
            line(d, 26, cy - 13, 52, cy - 4, 4, RED)
            line(d, 76, cy - 4, 102, cy - 13, 4, RED)
            arc(d, 64, my + 9, 10, 4, EYE, True)
        elif face == "surprised":
            arc(d, lx, cy - 18, 12, 3, EYE, True)
            arc(d, rx, cy - 18, 12, 3, EYE, True)
            d.circle(64, my + 2, 8, EYE); d.circle(64, my + 2, 5, BLACK)
        elif face == "thinking":
            line(d, rx - 6, cy - 24, rx + 14, cy - 28, 3, EYE)
            d.rect(66, my, 16, 3, EYE)
            for i in range(phase + 1):
                d.circle(100 + i * 9, 10 if talk else 14, 2, SKY)
        else:
            arc(d, 64, my - 6, 8, 3, EYE, False)
    if talk:
        rrect(d, 64, 109, 124, 28, 6, BUBBLE)
        for i in range(5):                  # la colita apunta a la boca
            d.rect(64 - i, 90 + i, i * 2 + 1, 1, BUBBLE)
        lines = d.pet_say
        top = 106 if len(lines) == 1 else 101
        for i, ln in enumerate(lines):
            d.text57(64 - len(ln) * 3, top + i * 10, ln, d.t_bubble)


ACCENTS = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u", "ñ": "n",
           "Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ñ": "N", "¿": "", "¡": ""}


def wrap_say(say):
    """Hasta dos renglones de 20 letras, sin tildes (la fuente es ASCII)."""
    say = "".join(ACCENTS.get(c, c if " " <= c <= "~" else "?") for c in str(say))[:PET_SAY_MAX]
    lines, cur = [], ""
    for word in say.split():
        while len(word) > 20:
            if cur:
                lines.append(cur); cur = ""
            lines.append(word[:20]); word = word[20:]
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= 20:
            cur += " " + word
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    return lines[:2]
