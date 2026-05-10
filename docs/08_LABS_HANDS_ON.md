# Laboratorios Hands-On (Práctica)

Este documento contiene retos prácticos diseñados para ser resueltos en sesiones de 1-2 horas.

---

## Lab 1: El Domador de Oscilaciones (PID)

> **Objetivo:** Encontrar los parámetros óptimos de control para que el robot sea rápido pero estable.

### Setup
1. Asegúrate de tener FiraSim abierto.
2. Ejecuta la estrategia `follow`:
   ```bash
   python runner.py yellow follow
   ```

### Tarea
1. Abre `strategies/beginner/strategy_follow_ball.py`.
2. Busca las variables `KP` y `BASE_SPEED`.
3. **Experimento A:** Sube `BASE_SPEED` a 100. ¿Qué pasa cuando el robot intenta girar?
4. **Experimento B:** Mantén `BASE_SPEED` en 40 y sube `KP` a 500. ¿Cómo vibra el robot?
5. **Reto:** Ajusta ambos valores para que el robot recorra todo el campo y toque la pelota sin dar más de una vuelta sobre sí mismo al llegar.

---

## Lab 2: El Portero "Infranqueable"

> **Objetivo:** Mejorar la defensa básica implementando una restricción de movimiento.

### Tarea
1. Abre `tactics/layered_tactics.py`.
2. Busca la función `goalie_tactic`.
3. Actualmente, el portero sigue la pelota en `Y` pero con un factor de `0.9`.
4. **Reto 1:** Haz que el portero nunca se mueva más allá de los postes del arco (aprox. +/- 0.20m en Y). Usa `self.skills.clip`.
5. **Reto 2:** Agrega una "zona de despeje". Si la pelota entra al área pequeña, el portero debe dejar de ser pasivo y embestir la pelota hacia adelante.

---

## Lab 3: El Atacante con "Cerebro" (Approach)

> **Objetivo:** Implementar la lógica de rodear la pelota antes de patear.

### Tarea
1. Abre `strategies/beginner/strategy_roles.py`.
2. Observa cómo el atacante va directo a `ball`.
3. **Reto:** Modifica el código para que el atacante primero vaya a un punto situado a 10cm *detrás* de la pelota (en dirección contraria al arco rival). Solo cuando esté cerca de ese punto, debe cambiar su objetivo a la pelota real.

---

## Lab 4: Del Simulador a la Realidad (Hardware)

> **Objetivo:** Entender cómo los comandos de Python llegan a un robot real.

### Setup
1. Ve a la carpeta `real_espnow_control/`.
2. Lee el `README.md` de esa sección.

### Tarea
1. Abre `real_espnow_control/pc_bridge/lemniscata_bridge.py`.
2. Este script actúa como un "traductor". Recibe comandos de `runner.py` y los envía por puerto serial a un ESP32.
3. **Reto:** Identifica la función que convierte los floats de velocidad (-100 a 100) en bytes para el protocolo serial. ¿Cómo se asegura que no enviemos valores basura?

---

## Lab 5: Tu Primera Certificación (VSSS Commander)

> **Objetivo:** Vencer al "Jefe Nivel 1" manteniendo un Índice de Estabilidad superior al 80%.

### Setup
1. Asegúrate de tener FiraSim abierto y en modo Play.
2. Abre una terminal y sitúate en la raíz del proyecto.

### Tarea
1. Ejecuta el evaluador automático:
   ```bash
   python core/evaluator.py --level 1 --strategy follow --duration 60
   ```
2. **Observa:** El script lanzará tu estrategia y un rival automáticamente.
3. **Analiza:** Al finalizar, abre el archivo `session_metrics.json`.
4. **Reto:** Si tu `stability_score` es bajo, ajusta el código en `strategies/beginner/strategy_follow_ball.py` y vuelve a intentarlo.
5. **Autodidaxia:** ¿Qué valores de Kp reducen el `angular_jitter` en el reporte?

---

## ¿Dudas?
Si te quedas trabado, revisa la sección de **[Conceptos Fundamentales](./concepts/DIFFERENTIAL_DRIVE.md)** o pregunta a los veteranos del grupo. ¡La robótica es un deporte de equipo!
