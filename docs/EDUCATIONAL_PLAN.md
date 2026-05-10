# Plan Educativo: Estrategia de Robótica VSSS
Este documento presenta una ruta de aprendizaje estructurada para estudiantes de ingeniería interesados en la categoría **VSSS (Very Small Size Soccer)**, utilizando este repositorio como base técnica.

---

## 1. Progresión de Aprendizaje

### Nivel 1: Conceptos Básicos (Fundamentos)
*   **Comunicaciones:** Entender el protocolo UDP y cómo recibir datos de visión de FiraSim.
*   **Serialización:** Uso de Google Protocol Buffers (Protobuf) para decodificar el estado del mundo y codificar comandos.
*   **Cinemática:** Control diferencial básico. ¿Cómo convertir una intención de movimiento en velocidades para las ruedas izquierda y derecha?
*   **Estrategia:** Implementación de `StrategyFollowBall`. El robot simplemente persigue la pelota sin considerar roles o equipo.

### Nivel 2: Tácticas (Comportamientos Específicos)
*   **Asignación de Roles:** Diferenciación entre Portero, Atacante y Soporte.
*   **Geometría Computacional:** Cálculo de puntos de interceptación y posicionamiento por detrás de la pelota (approach).
*   **Habilidades (Skills):** Creación de primitivas reutilizables como `drive_to_target` con control proporcional básico.
*   **Estrategia:** `StrategyRoles` y `StrategyAttackDefense`.

### Nivel 3: Estrategias Competitivas (Arquitectura Avanzada)
*   **Predicción:** Uso de la velocidad de la pelota para predecir su posición futura (`predict_ball`).
*   **Arquitectura en Capas:** Separación entre Planner (decisión), Tactics (comportamiento) y Skills (ejecución).
*   **Máquinas de Estado:** Cambio dinámico de tácticas basado en el contexto del juego (presión alta vs. defensa de bloque bajo).
*   **Estrategia:** `StrategyLayeredCompetitive` y `StrategyPressCounter`.

---

## 2. Conceptos Clave para Ingeniería

### Control Diferencial
Los robots de VSSS son robots móviles de dos ruedas independientes. El control se basa en ajustar las velocidades $V_L$ (rueda izquierda) y $V_R$ (rueda derecha). 
En este repositorio, calculamos el error angular ($\theta_{error}$) hacia el objetivo y usamos una ganancia $K_p$:
- $V_L = V_{base} - \theta_{error} \cdot K_p$
- $V_R = V_{base} + \theta_{error} \cdot K_p$

### Geometría para Robótica (Fútbol)
Para jugar bien, no basta con ir a la pelota. Necesitamos geometría:
1.  **Punto de Approach:** Es un punto situado unos 10-15cm detrás de la pelota, alineado con el arco rival. Si el robot llega primero a este punto, siempre pateará hacia adelante.
2.  **Vectores de Interceptación:** Usando la predicción de la pelota, calculamos un vector que cruce la trayectoria futura.

### Estrategias de Portería
El portero no "sigue" a la pelota. Su lógica es distinta:
*   **Restricción de Eje:** Se mueve principalmente en el eje vertical (Y) sobre una línea fija (X).
*   **Bisectriz del Ángulo de Tiro:** El portero se posiciona en el centro del ángulo formado por la pelota y los dos postes del arco.
*   **Predicción de Rebote:** Si la pelota viene rápido hacia una pared lateral, el portero debe predecir el rebote para no dejar el arco vacío.

### Redes UDP Multicast
La visión en VSSS se transmite vía **UDP Multicast**. A diferencia del UDP Unicast (punto a punto), el Multicast permite que un solo transmisor (el sistema de visión) envíe datos a múltiples suscriptores simultáneamente sin duplicar el tráfico. 
- El `runner.py` se une al grupo multicast `224.0.0.1` en el puerto `10002` para escuchar los paquetes de FiraSim.

---

## 3. Orquestación del Sistema (runner.py)

El archivo `runner.py` es el motor principal que sincroniza la visión con la ejecución de la lógica.

```mermaid
graph TD
    A[Inicio: runner.py] --> B[Parsear Argumentos: Equipo y Estrategia]
    B --> C[Inicializar Estrategia Seleccionada]
    C --> D[Abrir Sockets UDP: Vision y Command]
    D --> E{Bucle Principal ~60 FPS}
    E --> F[Recibir Paquete UDP Vision]
    F --> G[Decodificar Protobuf: Environment]
    G --> H[Llamar a strategy.calculate_commands]
    H --> I[Obtener Lista de Objetos Command]
    I --> J[Codificar Protobuf: Packet]
    J --> K[Enviar Paquete UDP Command]
    K --> L[Actualizar Métricas de Runtime]
    L --> E
    E --> M[Fin: KeyboardInterrupt]
```

---

## 4. Retos Prácticos para Alumnos

### Reto 1: El "Cruce de la Muerte"
**Objetivo:** Implementar una lógica de predicción en el portero.
1.  Abre `strategies/beginner/strategy_follow_ball.py`.
2.  Identifica el robot portero (ID 0).
3.  En lugar de usar `ball.y`, calcula una posición `target_y` usando la velocidad de la pelota:
    `target_y = ball.y + ball.vy * (tiempo_al_arco)`
4.  Asegúrate de que el portero no se salga del área pequeña.

### Reto 2: Perfeccionando el Tiro
**Objetivo:** Implementar el punto de "Approach".
1.  Crea una nueva táctica que calcule un punto a 15cm de la pelota en dirección opuesta al arco rival.
2.  Haz que el robot llegue a ese punto antes de intentar tocar la pelota.

---

## 5. Cómo contribuir al Plan
1. **Fase de Experimentación:** Modifica los parámetros $K_p$ en `skills_basic.py` para observar cómo cambia la estabilidad del robot.
2. **Desafío de Táctica:** Implementa una táctica de "Pase" en `tactics_layered.py`.
3. **Desafío de Estrategia:** Crea una estrategia que cambie de agresiva a defensiva si el equipo va ganando por más de 2 goles.
