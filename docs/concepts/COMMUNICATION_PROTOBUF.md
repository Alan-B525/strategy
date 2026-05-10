# Conceptos: Comunicación y Protobuf

> **Lo que aprenderás:** Cómo fluyen los datos entre el simulador y tu código usando UDP y Protocol Buffers.
> **Prerrequisitos:** Conocimiento básico de redes (IP, Puertos).
> **Tiempo estimado:** 15 minutos | **Nivel:** Principiante/Intermedio

## 1. El Ecosistema de Datos

En VSSS, la lógica de juego no corre dentro del simulador. Son programas separados que se comunican por la red:

```mermaid
graph LR
    F[FiraSim] -- Vision (UDP Multicast) --> R[Runner.py]
    R -- Comandos (UDP Unicast) --> F
```

- **Visión:** El simulador actúa como una cámara "dios" que envía la posición de todo (robots, pelota) a una dirección especial de red.
- **Comandos:** Tu estrategia decide qué velocidades quiere en las ruedas y las envía de vuelta al simulador.

## 2. ¿Qué es Protobuf?

**Protocol Buffers (Protobuf)** es un método de Google para serializar datos estructurados (como XML o JSON, pero más pequeño y rápido). 

En este proyecto, las estructuras de datos se definen en archivos `.proto` (dentro de `core/protobuf/`).

### ¿Por qué lo usamos?
1. **Velocidad:** En robótica, cada milisegundo cuenta. Protobuf es binario y muy eficiente.
2. **Tipado Fuerte:** Asegura que si esperas un número decimal, recibas un número decimal.

## 3. Ejemplo: Recibiendo la Visión

Mira este fragmento de `core/runner.py`:

```python
# Recibimos bytes por el socket
data, _ = self.vision_sock.recvfrom(2048)

# Los convertimos en un objeto de Python usable
env = Environment()
env.ParseFromString(data)

# Ahora podemos acceder a los datos:
ball_x = env.frame.ball.x
robot_0_y = env.frame.robots_yellow[0].y
```

## 4. Ejemplo: Enviando Comandos

Para mover los robots, empaquetamos las velocidades en un mensaje de comandos:

```python
packet = Packet()
cmd = packet.cmd.robot_commands.add()
cmd.id = 0
cmd.yellowteam = True
cmd.wheel_left = 40.0
cmd.wheel_right = 40.0

# Enviamos el paquete serializado
self.command_sock.sendto(packet.SerializeToString(), self.SIM_ADDR)
```

## 5. Reto Práctico: Inspeccionando el Tráfico

Si quieres ver los datos reales "volando" por tu red:
1. Abre una terminal y corre el script de prueba:
   ```bash
   python scripts/smoke_vision.py
   ```
2. Este script imprime los datos crudos que llegan de FiraSim. 
3. **Pregunta:** ¿Cuántos paquetes por segundo (FPS) estás recibiendo? (Pista: mira el tiempo entre impresiones).

## Resumen
- La comunicación es el "sistema nervioso" del robot.
- **UDP** se usa por su baja latencia (no espera confirmación).
- **Protobuf** convierte objetos complejos en ráfagas binarias eficientes.

---

**Siguiente Paso:** [Geometría para Fútbol](GEOMETRY_FOR_SOCCER.md)
