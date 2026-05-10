# Skills Explained: Navegación y Control

El archivo `skills_basic.py` contiene las habilidades fundamentales que permiten a los robots moverse de forma inteligente. La función más importante es `drive_to_target`.

---

## 1. Lógica de `drive_to_target`

Esta habilidad implementa un algoritmo de **seguimiento de punto** con control de orientación. Su objetivo es llevar al robot a un punto $(x, y)$ específico manteniendo el control sobre sus dos ruedas (tracción diferencial).

### Variables de Entrada Clave:
- `target`: El punto de destino.
- `base_speed`: La velocidad crucero deseada.
- `kp`: La constante de ganancia proporcional para el ángulo.
- `rotate_threshold`: El ángulo máximo (en radianes) antes de decidir que es mejor girar sobre el propio eje.

---

## 2. Control Proporcional de Ángulo

El error de ángulo ($\alpha$) es la diferencia entre la orientación actual del robot y la dirección hacia el objetivo.

### La Ecuación de Control
Cuando el robot está orientado hacia el objetivo, usamos una combinación de velocidad lineal ($v$) y velocidad angular ($\omega$):

1. **Velocidad Lineal ($v$):** Calculada a partir de la `base_speed` y suavizada según la distancia.
2. **Corrección Angular:** Se aplica usando la constante $k_p$:
   - `left = v - angle * kp`
   - `right = v + angle * kp`

### ¿Por qué funciona?
- Si el objetivo está a la **derecha** (`angle > 0`), la rueda derecha suma velocidad y la izquierda resta, haciendo que el robot gire a la derecha.
- Si el objetivo está a la **izquierda** (`angle < 0`), ocurre lo contrario.
- Si el error es **cero**, ambas ruedas giran a la misma velocidad $v$, moviendo al robot en línea recta.

---

## 3. Estados de Movimiento

El algoritmo decide qué hacer basándose en la distancia y el ángulo mediante una máquina de estados implícita:

### A. Giro sobre el eje (Spin)
Si el error de ángulo es muy grande (`abs(angle) > rotate_threshold`), el robot no intenta avanzar, ya que terminaría describiendo un círculo muy grande. En su lugar, hace un giro puro:
- `left = -rotate_speed`
- `right = rotate_speed`

### B. Movimiento y Ajuste
Si el ángulo es manejable, avanza y corrige el rumbo simultáneamente. La velocidad $v$ se reduce automáticamente si el robot está muy cerca del objetivo para evitar rebotes:
```python
gain = 1.0 if dist > 0.2 else (0.35 + 3.0 * dist)
v = base_speed * clip(gain, 0.20, 1.0)
```

---

## 4. Diagrama de Decisión

```mermaid
flowchart TD
    A[Inicio: drive_to_target] --> B{¿Distancia < stop_distance?}
    B -- Sí --> C[Velocidad = 0\nDetener]
    B -- No --> D{¿Ángulo > rotate_threshold?}
    D -- Sí --> E[Giro Puro\nSpin sobre el eje]
    D -- No --> F[Control Proporcional\nleft = v - angle*kp\nright = v + angle*kp]
    E --> G[Saturación/Clip\nLimitar a max_speed]
    F --> G
    G --> H[Enviar Comando a Ruedas]
```

---

## 5. Resumen para Estudiantes

Para optimizar este control en el campo, los ingenieros ajustan el valor de **$k_p$**:
- **$k_p$ muy bajo:** El robot tarda mucho en orientarse y se pasa de largo en las curvas.
- **$k_p$ muy alto:** El robot oscila violentamente de izquierda a derecha (inestable).
- **Control de Velocidad:** Observa cómo el `clip` actúa como un limitador de seguridad para no quemar los motores (o sobrepasar los límites del simulador).
