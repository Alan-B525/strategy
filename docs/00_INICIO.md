# 00 - Inicio Rapido

Este proyecto ejecuta estrategias de futbol robotico (VSSS) contra FiraSim.

## Requisitos

- Linux
- Python 3.10+
- FiraSim en ejecucion

## Instalacion

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Ejecucion Basica

Terminal 1:

```bash
python runner.py yellow pro
```

Terminal 2:

```bash
python runner.py blue press
```

## Estrategias Disponibles

- `follow`: los 3 robots siguen la pelota.
- `roles`: portero, atacante y apoyo fijos.
- `attack`: roles dinamicos de ataque-defensa.
- `pro`: demo competitiva con prediccion y ataque estructurado.
- `press`: demo competitiva de presion y contraataque.
- `layered`: estrategia competitiva por capas (state/roles/tacticas/skills).

## Flujo Recomendado (Educativo)

1. Ejecutar `pro` vs `press` para ver demostracion fuerte entre equipos.
2. Probar `attack` para una version intermedia comprensible.
3. Probar `roles` para explicar separacion por responsabilidades.
4. Probar `follow` como base simple de control diferencial.
5. Revisar `docs/04_COMO_CREAR_ESTRATEGIAS.md` para crear una estrategia nueva.
6. Seguir `docs/06_CURSO_BASICO_A_AVANZADO.md` como ruta completa de aprendizaje.
