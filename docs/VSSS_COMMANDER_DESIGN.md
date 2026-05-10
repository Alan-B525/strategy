# Diseño Técnico: VSSS Commander Extension

Este documento detalla el diseño de la herramienta de gamificación y evaluación para estudiantes del grupo de robótica VSSS.

## 1. Resumen del Proyecto
**VSSS Commander** es una extensión de VS Code diseñada para fomentar el aprendizaje autodidacta. Permite a los alumnos enfrentar su código contra "Jefes" (estrategias pre-calibradas) y recibir un diagnóstico técnico detallado en tiempo real.

---

## 2. Componentes del Sistema

### 2.1 Backend: El Evaluador (`core/evaluator.py`)
Script de Python encargado de la orquestación y recolección de datos.
- **Orquestador**: Lanza procesos de FiraSim y las estrategias de ambos equipos.
- **Árbitro**: Controla el tiempo de juego (120s) y las reglas básicas.
- **Collector**: Escucha los paquetes de visión y los comandos del alumno para calcular:
    - `stability_index`: Desviación estándar del error angular.
    - `motor_stress`: Integral del valor absoluto de la aceleración de ruedas.
    - `tactical_dominance`: Tiempo de posesión en zona de ataque.

### 2.2 Frontend: Dashboard (`src/view/`)
Aplicación React integrada como **Webview** en VS Code.
- **MUI v7**: Estética industrial/oscuro.
- **Recharts**: Visualización de telemetría.
- **Communication**: Recibe datos vía `window.postMessage` desde la extensión.

### 2.3 Extensión VS Code (`extension.ts`)
Puente entre el editor y el motor de robótica.
- **TreeView**: Lista de niveles (1-5) en la barra lateral.
- **Process Manager**: Ejecuta el evaluador en el contexto de WSL2.

---

## 3. Niveles de Desafío (Sparring)

| Nivel | Jefe | Teoría Vinculada |
| :--- | :--- | :--- |
| 1 | El Centinela | [Control Diferencial](concepts/DIFFERENTIAL_DRIVE.md) |
| 2 | El Muro | [Geometría VSSS](concepts/GEOMETRY_FOR_SOCCER.md) |
| 3 | La Avispa | [Asignación de Roles](EDUCATIONAL_PLAN.md) |
| 4 | El Estratega | [Predicción de Pelota](concepts/GEOMETRY_FOR_SOCCER.md) |
| 5 | El Maestro | [Arquitectura por Capas](06_CURSO_BASICO_A_AVANZADO.md) |

---

## 4. Registro de Decisiones (Decision Log)

- **ID-01**: Uso de Webview en lugar de navegador externo para reducir la fricción del usuario.
- **ID-02**: Separación de `evaluator.py` para facilitar pruebas sin interfaz (Headless).
- **ID-03**: Formato de métricas en JSON para compatibilidad total con herramientas de Data Science.

---

## 5. Plan de Implementación

### Fase 1: Motor de Evaluación (Python)
- Implementar `core/evaluator.py` con recolección de métricas básicas.
- Crear perfiles de dificultad para los 5 niveles.

### Fase 2: Dashboard (React)
- Configurar proyecto Vite + React con MUI v7.
- Crear componentes de telemetría (Radar y Line Charts).

### Fase 3: Integración VS Code
- Desarrollar la extensión en TypeScript.
- Configurar el empaquetado `.vsix`.

---

## 6. Supuestos y Riesgos
- **Supuesto**: El sistema corre sobre WSL2 Ubuntu.
- **Riesgo**: Latencia en la Webview al procesar datos a 60 FPS (Mitigación: throttling de datos a 10 FPS para visualización).
