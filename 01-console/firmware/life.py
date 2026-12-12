# Modo nativo: la mascota vive sola en la placa, sin IA ni Pi.
# Duerme de noche, tiene hambre a la hora de comer, reacciona al clima, se aburre,
# pasea y se acuerda de su amigo de la otra placa según cómo se llevan (pet.json).
# Se carga recién al entrar al modo "life", como pet_ui.
import time
import random

try:
    import ntptime
except ImportError:
    ntptime = None

TZ = -3 * 3600          # Argentina, sin horario de verano
SAY_MS = 9000           # cuánto queda la frase en el globo
HOLD_MS = 30000         # después de una frase que llegó del panel, no la pisa
GAP_MIN, GAP_MAX = 45, 150   # segundos entre ocurrencias

# Frases sin tildes (la fuente es ASCII), hasta 40 letras. {f} = el amigo.
MORNING = ("Buen dia! Ya estoy despierto", "Uh, que temprano...", "Arrancamos el dia!")
HUNGRY = ("Que hambre...", "Hora de comer algo rico", "Me comeria un byte entero")
RAIN = ("Se viene lluvia, ojo...", "Ni loco salgo con este clima")
HOT = ("Que calor, me derrito", "Hace calor, necesito aire")
COLD = ("Brr, que frio hace", "Quiero una mantita")
LOVE = ("Extrano a {f}...", "Que hara {f}?", "{f} es lo mas")
LIKE = ("Despues le cuento a {f}", "{f} me cae bien", "Me pregunto que hace {f}")
MEH = ("{f} es medio raro", "No entiendo a {f}")
DISLIKE = ("{f} me tiene cansado", "Ni me hables de {f}", "Hoy no quiero ver a {f}")
OWN = {
    "alien": ("Bip bop... digo, hola", "En mi planeta hay 3 lunas", "Me gusta el ruido del ventilador",
              "Humanos: raros pero buenos", "Aprendi una palabra: chamuyo", "Extrano mi nave",
              "Esa luz que titila me encanta"),
    "human": ("Quien me ceba un mate?", "Hoy estoy re dramatico", "Me falta musica de los 80",
              "Alguien vio mi termo?", "Que aburrido es esto...", "Necesito un chisme ya",
              "Dormi re mal, eh"),
    "face": ("Bip!", "Hoy es un buen dia", "Te cuento un chiste?", "Sonrei, che"),
}

state = None


class Life:
    def __init__(self):
        now = time.ticks_ms()
        self.next_ms = time.ticks_add(now, 3000)
        self.clear_ms = None
        self.hold_until = now
        self.synced = False
        self.sync_ms = now
        self.greeted = False


def start(d):
    global state
    state = Life()
    d.set_pet("happy", "", d.home_skin)


def heard(d):
    """Llegó una frase del panel (charla con IA): se queda en pantalla y la vida espera."""
    if state is None:
        return
    now = time.ticks_ms()
    state.hold_until = time.ticks_add(now, HOLD_MS)
    state.clear_ms = time.ticks_add(now, HOLD_MS)


def hour():
    """Hora local (0-23), o None si todavía no hay reloj."""
    s = state
    if not s.synced and ntptime is not None and time.ticks_diff(time.ticks_ms(), s.sync_ms) >= 0:
        try:
            ntptime.settime()       # UTC, tarda menos de un segundo
            s.synced = True
        except Exception:
            s.sync_ms = time.ticks_add(time.ticks_ms(), 60000)
    if not s.synced:
        return None
    return time.localtime(time.time() + TZ)[3]


def pick(options):
    return options[random.getrandbits(8) % len(options)]


def friend_line(d):
    f = d.home_friend
    if not f:
        return None
    name, affinity = f
    if affinity >= 40:
        face, bank = "love", LOVE
    elif affinity >= 12:
        face, bank = "happy", LIKE
    elif affinity > -12:
        face, bank = "thinking", MEH
    else:
        face, bank = "angry", DISLIKE
    return face, pick(bank).replace("{f}", name)


def thought(d, h):
    """Qué se le ocurre ahora: la hora, el clima, el amigo o algo propio."""
    w = d.weather.data
    options = []
    if h is not None and 8 <= h < 10 and not state.greeted:
        state.greeted = True
        return "happy", pick(MORNING)
    if h is not None and (12 <= h < 14 or 20 <= h < 22):
        options.append(("thinking", pick(HUNGRY)))
    if w:
        if (w.get("rain") or 0) >= 60 or w.get("code", 0) >= 51:
            options.append(("sad", pick(RAIN)))
        elif w.get("temp", 20) >= 30:
            options.append(("sad", pick(HOT)))
        elif w.get("temp", 20) <= 10:
            options.append(("sad", pick(COLD)))
    line = friend_line(d)
    if line:
        options.append(line)
        options.append(line)
    options.append((pick(("happy", "neutral", "surprised", "thinking")), pick(OWN.get(d.pet_skin, OWN["face"]))))
    return pick(options)


def tick(d, now):
    s = state
    if s is None:
        start(d)
        s = state
    if s.clear_ms is not None and time.ticks_diff(now, s.clear_ms) >= 0:
        s.clear_ms = None
        d.set_pet(pick(("neutral", "happy")), "", d.home_skin)   # vuelve a pasear
    if time.ticks_diff(now, s.hold_until) < 0 or time.ticks_diff(now, s.next_ms) < 0:
        return
    h = hour()
    if h is not None and (h >= 23 or h < 8):
        # De noche duerme. Se revisa cada minuto por si amanece.
        if d.pet_face != "sleepy":
            d.set_pet("sleepy", "Zzz...", d.home_skin)
        s.next_ms = time.ticks_add(now, 60000)
        s.greeted = False
        return
    if d.weather.due(now):
        d.weather.fetch()
        now = time.ticks_ms()
    face, say = thought(d, h)
    d.set_pet(face, say, d.home_skin)
    s.clear_ms = time.ticks_add(now, SAY_MS)
    s.next_ms = time.ticks_add(now, (GAP_MIN + random.getrandbits(8) % (GAP_MAX - GAP_MIN)) * 1000)
