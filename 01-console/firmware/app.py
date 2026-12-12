"""Conecta el ESP32 a la red local y sirve una API pequeña protegida por token."""

import json
import gc
import machine
import network
import socket
import time
from machine import Pin
from wifi_secrets import API_TOKEN, WIFI_PASSWORD, WIFI_SSID
# display_ui se importa después de conectar el Wi-Fi: compilarlo ocupa mucha
# memoria y, si va primero, el Wi-Fi no tiene dónde arrancar ("WiFi Out of Memory").
MODES = ()
from weather import valid_city

LED_PIN = 23
led = Pin(LED_PIN, Pin.OUT)
started_at = time.ticks_ms()
ip_address = ""
display = None


def connect_wifi():
    global ip_address
    if not WIFI_SSID or not API_TOKEN:
        raise RuntimeError("Completá WIFI_SSID y WIFI_PASSWORD en wifi_secrets.py antes de subir el programa.")

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    # Sin ahorro de energía: con él la radio duerme entre paquetes, el ping sube a
    # cientos de ms y las peticiones al panel se cortan con ETIMEDOUT.
    try:
        wlan.config(pm=wlan.PM_NONE)
    except (AttributeError, ValueError):
        pass
    if not wlan.isconnected():
        print("Conectando al Wi-Fi de 2,4 GHz...")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)

    deadline = time.ticks_add(time.ticks_ms(), 25000)
    while not wlan.isconnected() and time.ticks_diff(deadline, time.ticks_ms()) > 0:
        time.sleep_ms(250)

    while not wlan.isconnected():
        print("No se conectó. Revisá wifi_secrets.py; vuelvo a intentar en 10 s.")
        time.sleep(10)
        wlan.disconnect()    # sin esto, el reintento falla con "sta is connecting"
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        deadline = time.ticks_add(time.ticks_ms(), 25000)
        while not wlan.isconnected() and time.ticks_diff(deadline, time.ticks_ms()) > 0:
            time.sleep_ms(250)

    ip_address = wlan.ifconfig()[0]
    print("Wi-Fi conectado. IP local:", ip_address)
    return wlan


PET_MAX = 4096       # tamaño máximo de pet.json


def display_ui_life_heard():
    import life
    life.heard(display)


def send_json(client, status, payload):
    body = json.dumps(payload).encode()
    reason = "OK" if status == 200 else "Bad Request" if status == 400 else "Unauthorized" if status == 401 else "Not Found"
    header = (
        "HTTP/1.1 %d %s\r\n" % (status, reason)
        + "Content-Type: application/json\r\n"
        + "Content-Length: %d\r\n" % len(body)
        + "Cache-Control: no-store\r\n"
        + "Connection: close\r\n\r\n"
    ).encode()
    remaining = header + body
    while remaining:
        sent = client.send(remaining)
        if sent <= 0:
            break
        remaining = remaining[sent:]


def receive_request(client):
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = client.recv(512)
        if not chunk:
            return None
        data += chunk

    header_bytes, body = data.split(b"\r\n\r\n", 1)
    lines = header_bytes.decode().split("\r\n")
    request_line = lines[0].split()
    if len(request_line) < 2:
        return None

    headers = {}
    for line in lines[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()

    length = int(headers.get("content-length", "0"))
    while len(body) < length:
        chunk = client.recv(512)
        if not chunk:
            return None
        body += chunk

    return request_line[0], request_line[1].split("?", 1)[0], headers, body[:length]


def serve_client(client):
    client.settimeout(3)
    request = receive_request(client)
    if request is None:
        send_json(client, 400, {"error": "invalid_request"})
        return

    method, path, headers, body = request
    if headers.get("authorization", "") != "Bearer " + API_TOKEN:
        send_json(client, 401, {"error": "unauthorized"})
        return

    if method == "GET" and path == "/api/status":
        uptime = time.ticks_diff(time.ticks_ms(), started_at) // 1000
        send_json(client, 200, {"online": True, "led": bool(led.value()), "uptime": uptime, "ip": ip_address, "display": display.mode, "scene": display.current(), "textSupported": True, "petMemory": True, "rssi": display.read_rssi(), "weatherCity": display.weather.city["name"], "weather": display.weather.data, "pet": {"face": display.pet_face, "skin": display.pet_skin, "say": " ".join(display.pet_say)}})
        return False

    if method == "POST" and path == "/api/display":
        try:
            command = json.loads(body.decode())
            mode = command.get("mode")
            if mode not in MODES:
                raise ValueError("unsupported display mode")
        except (ValueError, TypeError, AttributeError):
            send_json(client, 400, {"error": "invalid_display_mode"})
            return False
        message = command.get("text", "")
        if mode == "text":
            allowed = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .!?:-"
            lines = message.split("\n") if isinstance(message, str) else []
            if not 1 <= len(lines) <= 2 or any(
                not line.strip() or len(line) > 15 or any(char not in allowed for char in line)
                for line in lines
            ):
                send_json(client, 400, {"error": "invalid_display_text"})
                return False
        if mode in ("weather", "forecast") and "city" in command:
            city = valid_city(command["city"])
            if city is None:
                send_json(client, 400, {"error": "invalid_city"})
                return False
            display.weather.set_city(city)
        if mode == "pet" and not isinstance(message, str):
            message = ""
        if mode == "pet" and display.mode == "life":
            # En modo nativo, la frase que llega (charla con IA) se muestra sin salir del modo.
            display.set_pet(command.get("face"), message, command.get("skin"))
            display_ui_life_heard()
        else:
            display.set_mode(mode, message)
            if mode == "pet":
                display.set_pet(command.get("face"), None, command.get("skin"))
        # Dibujar la nueva escena antes de confirmar el comando al panel.
        display.update()
        send_json(client, 200, {"online": True, "display": mode})
        return False

    # La memoria de la mascota (pet.json): la lee y la escribe el Núcleo.
    if method == "GET" and path == "/api/pet":
        try:
            with open("pet.json") as f:
                memory = json.load(f)
        except (OSError, ValueError):
            memory = {}
        send_json(client, 200, memory)
        return False

    if method == "POST" and path == "/api/pet":
        try:
            if len(body) > PET_MAX:
                raise ValueError("too big")
            memory = json.loads(body.decode())
            if not isinstance(memory, dict) or memory.get("skin") not in ("alien", "human", "face"):
                raise ValueError("invalid pet")
        except (ValueError, TypeError, AttributeError, UnicodeError):
            send_json(client, 400, {"error": "invalid_pet"})
            return False
        with open("pet.json", "w") as f:
            f.write(body.decode())
        display.reload_home()
        send_json(client, 200, {"online": True, "saved": len(body)})
        return False

    if method == "POST" and path == "/api/led":
        try:
            command = json.loads(body.decode())
            if not isinstance(command.get("on"), bool):
                raise ValueError("on must be boolean")
        except (ValueError, TypeError, AttributeError):
            send_json(client, 400, {"error": "expected_json_boolean_on"})
            return False
        led.value(1 if command["on"] else 0)
        send_json(client, 200, {"online": True, "led": bool(led.value())})
        return False

    if method == "POST" and path == "/api/restart":
        send_json(client, 200, {"online": True, "restarting": True})
        return True

    send_json(client, 404, {"error": "not_found"})
    return False


def main():
    # MicroPython agranda su memoria tomando la del sistema antes de juntar la basura,
    # y así dejaba sin lugar al Wi-Fi y a la pantalla. Con un umbral junta la basura
    # cada 12 KB asignados y no crece.
    gc.collect()
    gc.threshold(12 * 1024)
    connect_wifi()
    gc.collect()
    # El bus SPI de la pantalla pide memoria del sistema (DMA): se abre antes de que
    # Python agrande su memoria al cargar display_ui.
    spi = machine.SPI(1, baudrate=20000000, polarity=0, phase=0,
                      sck=Pin(14), mosi=Pin(13), miso=Pin(12))
    global display, MODES
    import display_ui
    MODES = display_ui.MODES
    gc.collect()
    display = display_ui.Display(ip_address, spi)
    display.update()
    led.value(0)
    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", 80))
    server.listen(2)
    server.settimeout(0)     # sin espera: la pantalla se redibuja en cada vuelta
    print("API local lista en el puerto 80. Token requerido para cada orden.")
    try:
        import esp32
        print("memoria libre: python", gc.mem_free(), "sistema", sum(h[1] for h in esp32.idf_heap_info(esp32.HEAP_DATA)))
    except Exception:
        pass

    beat = time.ticks_ms()
    while True:
        if time.ticks_diff(time.ticks_ms(), beat) >= 30000:
            # Latido por USB: memoria libre y Wi-Fi, para diagnosticar cuelgues.
            beat = time.ticks_ms()
            print("latido", time.ticks_diff(beat, started_at) // 1000, "s libre", gc.mem_free(),
                  "wifi", network.WLAN(network.STA_IF).isconnected(), "escena", display.current())
        try:
            client, _address = server.accept()
            client.setblocking(True)
        except OSError:
            display.update()
            time.sleep_ms(2)     # deja respirar al Wi-Fi sin frenar la pantalla
            continue
        restart = False
        try:
            restart = serve_client(client)
        except Exception as error:
            print("Error al atender una petición:", error)
        finally:
            client.close()
        if restart:
            time.sleep_ms(200)
            machine.reset()


main()
