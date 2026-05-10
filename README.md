# VSSS Soccer Lab (Educativo + Agentes)

Repositorio orientado a la formación técnica, experimentación y competencia en fútbol robótico VSSS.

Incluye estrategias funcionales para clases, dos estrategias demo competitivas para sparring en FiraSim y una estrategia por capas para evolucion avanzada.

## Inicio Rapido

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 core/runner.py yellow pro
```

Con metricas runtime (recomendado para benchmark):

```bash
python3 core/runner.py yellow pro --metrics-interval 5 --metrics-file metrics_yellow_pro.jsonl --max-seconds 120
```

En otra terminal:

```bash
python3 core/runner.py blue press
```

## Estrategias Disponibles

- `follow`: seguimiento de pelota con control diferencial funcional.
- `attack`: asignacion dinamica atacante-soporte-defensor.
- `roles`: estrategia educativa de roles fijos (portero, atacante, apoyo).
- `pro`: estrategia demo con portero fijo, atacante/support dinamicos y finalizacion.
- `press`: estrategia demo con presion alta, bloqueo y contraataque.
- `layered`: estrategia competitiva por capas (state -> roles -> tacticas -> skills).

## Estructura Principal

- `runner.py`: ciclo de ejecucion, sockets UDP, parseo y envio.
- `core/`: clases base del motor de estrategia y protobufs.
- `strategies/`: implementaciones de estrategias (beginner, intermediate, competitive).
- `skills/`: primitivas reutilizables de movimiento/intercepcion.
- `tactics/`: tacticas desacopladas que orquestan skills.
- `docs/`: guias educativas, arquitectura y plan de estudio.
- `docs/tools/`: herramientas interactivas de aprendizaje (Simulador de Control Diferencial).
- `tests/`: pruebas unitarias y fixtures.
- `scripts/`: smoke tests para validar vision y comandos.
- `examples/`: ejemplo minimo para crear estrategias nuevas.

## 🎓 Guía para Estudiantes

Si acabas de entrar al grupo, ¡bienvenido! Hemos preparado una ruta de aprendizaje estructurada:

1.  **[Conceptos Fundamentales](docs/concepts/DIFFERENTIAL_DRIVE.md)**: Entiende la física y comunicación de los robots.
2.  **[Instalación en Windows/WSL](docs/09_WINDOWS_WSL_SETUP.md)**: Configura tu entorno en Windows paso a paso.
3.  **[Plan Educativo](docs/EDUCATIONAL_PLAN.md)**: Conoce las etapas de tu formación.
4.  **[Laboratorios Prácticos](docs/08_LABS_HANDS_ON.md)**: Pon a prueba tus habilidades con retos específicos.
5.  **[Uso del VSSS Commander](docs/10_VSSS_COMMANDER_USER_GUIDE.md)**: Tutorial paso a paso para medir tus estrategias con datos.
6.  **[Curso Completo](docs/06_CURSO_BASICO_A_AVANZADO.md)**: Una ruta de 12 semanas para dominar VSSS.

### Herramientas Interactivas
-   **[Simulador de Control Diferencial](docs/tools/differential_drive_sim.html)**: Visualiza el impacto de Kp y Velocidad.
-   **[Simulador de Predicción](docs/tools/ball_prediction_sim.html)**: Entiende la física de la pelota.

## Inicio Rápido


- `docs/00_INICIO.md`
- `docs/01_ARQUITECTURA.md`
- `docs/02_ESTRATEGIAS.md`
- `docs/03_FIRASIM_SETUP_Y_PRUEBAS.md`
- `docs/04_COMO_CREAR_ESTRATEGIAS.md`
- `docs/05_DEMO_COMPETITIVA.md`
- `docs/06_CURSO_BASICO_A_AVANZADO.md`
- `docs/EDUCATIONAL_PLAN.md` (¡Nuevo!)

## Pruebas

Pruebas unitarias:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

Smoke tests (con FiraSim activo):

```bash
python scripts/smoke_vision.py
python scripts/smoke_command.py
```

## Sparring Recomendado

Para una demostracion de nivel alto:

```bash
python runner.py yellow pro
python runner.py blue press
```

Sparring con arquitectura por capas:

```bash
python runner.py yellow layered
python runner.py blue press
```
