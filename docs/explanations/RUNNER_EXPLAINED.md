# Runner Explained: El Corazón del Sistema

El archivo `runner.py` actúa como el orquestador principal del sistema de control de robots VSSS. Su función es conectar los datos de visión del simulador (FiraSim) con la lógica de las estrategias y enviar los comandos de vuelta a los robots.

Para un estudiante de ingeniería, este archivo es un excelente ejemplo de un **sistema de control de tiempo real** sobre redes UDP.

---

## 1. Gestión de Sockets UDP

El sistema utiliza el protocolo **UDP (User Datagram Protocol)** por su baja latencia. A diferencia de TCP, UDP no garantiza la entrega ni el orden, pero es mucho más rápido, lo cual es crítico cuando necesitamos procesar ~60 paquetes por segundo.

### Configuración del Socket de Visión
```python
vision_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
vision_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
vision_socket.bind((VISION_IP, VISION_PORT))
vision_socket.setblocking(False)
```
- `SO_REUSEADDR`: Permite que múltiples procesos escuchen en el mismo puerto (útil si quieres correr varias estrategias a la vez).
- `setblocking(False)`: Configura el socket como **no bloqueante**. Esto significa que si no hay datos disponibles, el programa continúa en lugar de quedarse esperando infinitamente.

---

## 2. Suscripción a Multicast

FiraSim publica los datos de visión mediante **Multicast**. Esto permite que un solo paquete de datos sea recibido por muchos clientes en la red sin que el servidor tenga que enviar copias individuales.

### ¿Cómo nos unimos al grupo?
```python
multicast_ip = ipaddress.ip_address(VISION_MULTICAST_ADDRESS)
if multicast_ip.is_multicast:
    mreq = socket.inet_aton(VISION_MULTICAST_ADDRESS) + socket.inet_aton("0.0.0.0")
    vision_socket.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
```
- `IP_ADD_MEMBERSHIP`: Es la operación de red que le indica al sistema operativo: "Quiero recibir los paquetes enviados a esta dirección multicast".
- `mreq`: Combina la IP del grupo (ej. `224.0.0.1`) con la interfaz local (`0.0.0.0` para todas).

---

## 3. Ciclo de Control de Tiempo Real (~60 FPS)

El bucle principal (`while True`) está diseñado para ejecutarse a una frecuencia constante.

### El Flujo de Trabajo
1. **Recibir**: Lee el paquete Protobuf de visión.
2. **Decodificar**: Deserializa los datos binarios a objetos Python (`env.ParseFromString(data)`).
3. **Calcular**: Ejecuta `strategy.calculate_commands(env)` para obtener las velocidades.
4. **Enviar**: Empaqueta los comandos y los envía vía UDP al puerto de comandos.
5. **Dormir**: El comando `time.sleep(0.016)` asegura que el ciclo no consuma el 100% de la CPU y se mantenga cerca de los 60 Hz (1/60 ≈ 0.0166s).

### Diagrama de Flujo del Runner
```mermaid
sequenceDiagram
    participant FiraSim
    participant Runner
    participant Estrategia

    loop Cada ~16ms
        FiraSim->>Runner: Paquete UDP Multicast (Visión)
        Runner->>Runner: Deserializar Protobuf
        Runner->>Estrategia: Entregar "Environment"
        Estrategia->>Estrategia: Calcular Tácticas
        Estrategia-->>Runner: Lista de Comandos
        Runner->>FiraSim: Paquete UDP (Ruedas L/R)
        Runner->>Runner: Reportar Métricas
    end
```

---

## 4. Métricas y Robustez

El runner incluye una clase `RuntimeMetrics` que monitorea:
- **FPS reales**: Cuántos ciclos se completan por segundo.
- **Pérdida de paquetes**: Si pasan más de 2 segundos sin visión, emite un aviso (`WARN`).
- **Errores de Parseo**: Protege el sistema si llega un paquete corrupto.

Esta arquitectura asegura que, aunque una parte falle o se retrase, el sistema intente recuperarse en el siguiente frame.
