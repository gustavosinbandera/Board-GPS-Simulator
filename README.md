# Simulador Board GPS

El nombre del broker se lee de `~/.config/board-mqtt-local.json` (fuera del repositorio): `{"broker_host":"broker.example.ts.net"}`. Mantén ese archivo privado y no incluyas credenciales en él ni en Git.

Abre `iniciar.command` para arrancar el servidor local y abrir la interfaz. Mantén abierta la ventana Terminal; al cerrarla se detiene el simulador. Necesita el entorno Python `~/Projects/tuya-local-setup/.venv` con paho-mqtt, el broker de la Mac y su configuración TLS existente. Publica el estado simulado al cambiar controles y cada cinco segundos en `esp32/board-gps-sim/telemetry`, QoS 1 y sin retener. En MQTT Bridge Manager suscríbete a `esp32/#` y abre Dispositivos. El mensaje incluye `simulation: true`, entradas, salidas y GPS. Si abres `index.html` directamente, la UI funciona sin MQTT. No guarda estado entre sesiones y no controla hardware.

El mapa procede del esquema `esp32wroomgps.pdf`, hojas 1 y 2. Los nombres INE externos 1–4 y 6–9 corresponden respectivamente a INI1–INI8. Las salidas OUTI1–OUTI8 van a OUTE1–OUTE8. GPIO22 se comparte entre INI8 y CLK2; GPIO18/19 conectan CLK1/DATA1 también al módulo. GPIO16/17 son RX2/TX2. No se ha verificado físicamente la placa, el tipo exacto del módulo, el firmware ni el protocolo GPS. Niveles lógicos simulados no representan polaridades eléctricas reales. GPIO de arranque, tensiones, corrientes y conectores requieren revisión antes de conectar dispositivos.

La interfaz es un prototipo sin integración con la placa: la compatibilidad futura requerirá firmware, protocolo y un adaptador real, además de validar el esquema y su revisión. No se garantiza compatibilidad física o funcional solo por usar el mismo mapa. Ninguna salida puede accionar un dispositivo real.
