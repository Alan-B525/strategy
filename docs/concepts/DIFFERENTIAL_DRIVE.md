# Conceptos: Control Diferencial

> **Lo que aprenderás:** La matemática detrás del movimiento de los robots VSSS y cómo implementarlo en código.
> **Prerrequisitos:** Conocimientos básicos de trigonometría (Seno, Coseno, Arcotangente).
> **Tiempo estimado:** 20 minutos | **Nivel:** Principiante (Ingeniería)

## 1. El Modelo Físico

Un robot de fútbol VSSS es un **Robot Móvil de Tracción Diferencial**. Esto significa que tiene dos ruedas independientes accionadas por motores distintos.

### Parámetros del Robot
- $L$: Distancia entre las ruedas (ancho de vía).
- $R$: Radio de las ruedas.
- $V_L$: Velocidad de la rueda izquierda.
- $V_R$: Velocidad de la rueda derecha.

### Velocidad Lineal y Angular
La velocidad del centro del robot ($v$) y su velocidad de rotación ($\omega$) dependen de las ruedas:

$$v = \frac{V_R + V_L}{2}$$
$$\omega = \frac{V_R - V_L}{L}$$

## 2. Control Proporcional (P)

Para que el robot llegue a un punto $(x, y)$, primero debe orientarse hacia él. El error de orientación es la diferencia entre el ángulo actual del robot ($\theta$) y el ángulo hacia el objetivo ($\alpha$):

$$\theta_{error} = \alpha - \theta$$

### La Ecuación de Control
En este repositorio, usamos una simplificación práctica del control proporcional:

- $V_L = V_{base} - \theta_{error} \cdot K_p$
- $V_R = V_{base} + \theta_{error} \cdot K_p$

Donde:
- **$V_{base}$**: Determina qué tan rápido avanza el robot.
- **$K_p$**: Determina qué tan "agresivo" es el robot para corregir su rumbo.

> **Tip:** Si $K_p$ es muy alto, el robot oscilará violentamente. Si es muy bajo, tardará mucho en girar.

## 3. Implementación en Python

Mira cómo se traduce esto en el archivo `skills/basic_movement.py`:

```python
# Simplificación del código real
def drive_to_target(robot, target, base_speed, kp):
    angle_error = angle_to(robot, target) # Calculado con math.atan2
    
    left = base_speed - angle_error * kp
    right = base_speed + angle_error * kp
    
    return left, right
```

## 4. Reto Práctico: El Simulador Interactivo

No necesitas encender el simulador completo para entender esto. Hemos creado una herramienta ligera en HTML/JS.

### Instrucciones:
1. Abre el archivo `docs/tools/differential_drive_sim.html` en tu navegador.
2. Modifica el slider de **Kp**.
3. Observa cómo cambia la trayectoria del robot hacia el punto azul.
4. **Desafío:** Encuentra el valor de $K_p$ que permite al robot llegar al objetivo en el menor tiempo posible sin oscilar más de 2 veces.

## 5. Casos Especiales

### ¿Qué pasa si el objetivo está detrás?
Si el ángulo es muy grande (ej: > 90 grados), el robot debería rotar sobre su propio eje antes de avanzar.
En nuestro código:
```python
if abs(angle_error) > 1.7: # Aprox 100 grados
    return -rotate_speed, rotate_speed
```

## Resumen
- Los robots VSSS se mueven variando la velocidad relativa de sus ruedas.
- El **Control Proporcional** usa el error angular para decidir cuánto frenar una rueda y acelerar la otra.
- El equilibrio entre **Velocidad Base** y **Ganancia Proporcional ($K_p$)** es la clave de un buen movimiento.

---

**Siguiente Paso:** [Comunicación y Protobuf](COMMUNICATION_PROTOBUF.md)
