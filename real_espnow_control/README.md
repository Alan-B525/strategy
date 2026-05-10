# Control Real por ESP-NOW (PC -> ESP32 TX -> ESP32 RX Robot)

Este modulo agrega una prueba completa para replicar en robot real el movimiento generado en simulacion.

Incluye:
- `esp32_tx_pc_bridge`: firmware del ESP32 conectado por USB a la PC. Recibe `seq,left,right,alive` por serial y lo reenvia por ESP-NOW.
- `esp32_rx_robot`: firmware del ESP32 del robot. Recibe ESP-NOW y mueve motores diferenciales con failsafe.
- `pc_bridge/lemniscata_bridge.py`: genera lemniscata y envia comandos al TX. Opcionalmente envia tambien al simulador.

## 🛠️ Perspectiva de Ingeniería

### ¿Por qué ESP-NOW?
A diferencia del Wi-Fi estándar (TCP/IP), **ESP-NOW** es un protocolo de capa de enlace de baja potencia y baja latencia desarrollado por Espressif. 
- **Ventaja:** No hay proceso de "handshake" o asociación a un router. Los datos se envían casi instantáneamente, lo cual es crítico para que un robot responda a 60 FPS.
- **Desafío:** No garantiza la entrega (no hay reintentos automáticos como en TCP). Por eso implementamos un **Failsafe** en el robot.

### El Puente Serial (UART)
La PC no puede hablar ESP-NOW directamente. El `esp32_tx_pc_bridge` actúa como un **Gateway**:
1. Recibe bytes por USB (Serial/UART).
2. Valida que el formato sea correcto.
3. Envía el paquete por aire usando la MAC del robot.

### Restricciones de Tiempo Real
Si tu lógica de Python tarda 50ms en calcular y el enlace de radio tarda otros 50ms, el robot estará viendo el pasado. En robótica competitiva, luchamos por mantener la latencia total por debajo de **16ms**.

---

## 1) Preparar Python en la PC

Desde la raiz del repo:

```bash
pip install pyserial
```

## 2) Cargar firmware en ambos ESP32

### 2.1 ESP32 RX (robot)

```bash
cd real_espnow_control/esp32_rx_robot
pio run -t upload
pio device monitor
```

Anota la MAC local que imprime el monitor (`[RX] MAC local: ...`).

### 2.2 ESP32 TX (PC)

Edita la MAC en:
- `real_espnow_control/esp32_tx_pc_bridge/src/main.cpp`
- variable `ROBOT_PEER_MAC`

Luego carga:

```bash
cd real_espnow_control/esp32_tx_pc_bridge
pio run -t upload
pio device monitor
```

Anota tambien la MAC local del TX para debugging.

## 3) Ejecutar prueba lemniscata

Con TX conectado por USB, desde raiz del repo:

```bash
python real_espnow_control/pc_bridge/lemniscata_bridge.py \
  --serial-port /dev/ttyUSB0 \
  --baud 115200 \
  --amp 0.25 \
  --period 10.0
```

## 4) Prueba simultanea en simulador + real (opcional)

Si quieres replicar el mismo comando tambien en FiraSim:

```bash
python real_espnow_control/pc_bridge/lemniscata_bridge.py \
  --serial-port /dev/ttyUSB0 \
  --send-sim \
  --sim-ip 127.0.0.1 \
  --sim-port 20011 \
  --robot-id 0 \
  --team yellow
```

## 5) Ajustes recomendados

- Seguridad inicial:
  - En RX, deja `MAX_PWM=110` o menor en `src/main.cpp`.
- Si el robot gira al reves:
  - invierte signo en `applyCommand` o cambia cableado de motor correspondiente.
- Si vibra en bajas velocidades:
  - aumenta `DEADZONE_PWM`.
- Si la trayectoria se deforma mucho:
  - ajusta `--kv`, `--kw`, `--amp`, `--period` en el script.

## 6) Failsafe implementado

- Si RX no recibe paquetes por `FAILSAFE_TIMEOUT_MS` (250 ms), para motores.
- Si `alive=0`, para motores.
- Al cerrar `lemniscata_bridge.py` con Ctrl+C, se envian varios STOP.

## 7) Formato serial esperado por TX

Linea ASCII terminada en `\n`:

- `seq,left,right,alive`
- o `left,right`

Rango recomendado de `left/right`: `[-100, 100]`.
