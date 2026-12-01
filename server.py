#!/usr/bin/env python3
"""Local UI and explicitly simulated MQTT telemetry, never hardware control."""
import json
import pathlib
import secrets
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import paho.mqtt.client as mqtt

BASE = pathlib.Path(__file__).resolve().parent
HOME = pathlib.Path.home()
TOPIC = 'esp32/board-gps-sim/telemetry'
TOKEN = secrets.token_urlsafe(32)
connected = threading.Event()
credentials = dict(line.split(':', 1) for line in (HOME / '.config/mosquitto-mac/credenciales.txt').read_text().splitlines() if ':' in line)
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id='board-gps-sim-' + secrets.token_hex(6))
client.username_pw_set(credentials['usuario'].strip(), credentials['contraseña'].strip())
client.tls_set(ca_certs=str(HOME / 'Projects/broker-mqtt/ca.crt'))
def on_connect(client, userdata, flags, reason_code, properties):
    if not reason_code.is_failure:
        connected.set()
        print('Conectado al broker MQTT de la Mac.', flush=True)
    else:
        print('El broker rechazó la conexión MQTT.', flush=True)
def on_disconnect(client, userdata, flags, reason_code, properties):
    connected.clear()
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.connect_async(json.loads((HOME / '.config/board-mqtt-local.json').read_text())['broker_host'], 8883, 30)
client.loop_start()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    def reply(self, status, body, content_type):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path != '/' or self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}':
            return self.reply(404, b'Not found', 'text/plain')
        self.reply(200, (BASE / 'index.html').read_bytes(), 'text/html; charset=utf-8')
    def do_POST(self):
        origin = f'http://127.0.0.1:{self.server.server_port}'
        if (self.path != '/state' or self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}'
                or self.headers.get('Origin') != origin or not secrets.compare_digest(self.headers.get('X-Simulator-Token', ''), TOKEN)):
            return self.reply(403, b'{"ok":false}', 'application/json')
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length <= 0 or length > 4096: raise ValueError()
            state = json.loads(self.rfile.read(length))
            if (not isinstance(state, dict) or state.get('simulation') is not True or state.get('device') != 'board-gps-sim'
                or any(not isinstance(state.get(key), list) or len(state[key]) != 8 or any(type(v) is not bool for v in state[key]) for key in ('inputs', 'outputs'))
                or not isinstance(state.get('gps'), dict)):
                raise ValueError()
            state['timestamp'] = int(time.time())
            ok = False
            if connected.is_set():
                result = client.publish(TOPIC, json.dumps(state, separators=(',', ':'), allow_nan=False), qos=1, retain=False)
                result.wait_for_publish(timeout=3)
                ok = result.is_published()
            self.reply(200, json.dumps({'ok': ok}).encode(), 'application/json')
        except (ValueError, TypeError, RuntimeError, UnicodeError):
            self.reply(400, b'{"ok":false}', 'application/json')

server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
url = f'http://127.0.0.1:{server.server_port}/#token={TOKEN}'
print('Simulador activo. Mantén esta ventana abierta; ciérrala para detenerlo.', flush=True)
print('Tema MQTT:', TOPIC, flush=True)
webbrowser.open(url)
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
finally:
    server.server_close()
    client.disconnect()
    client.loop_stop()
