# 05 - Demo Competitiva

Este documento resume la base de diseno de las estrategias demo competitivas incluidas en este repositorio.

## Objetivo

Tener dos estrategias de demostracion para partidos hoy mismo en FiraSim:

- `pro`: control territorial con finalizacion estructurada.
- `press`: presion alta y contraataque.

## Inspiracion Tecnica

Se revisaron repositorios publicos del ecosistema VSSS/FiraSim para extraer patrones (sin copiar codigo):

- project-neon/NeonFC
- unball/UnBrain
- ThundeRatz/VSSSProtoComm

Patrones tomados:

1. Asignacion de roles segun contexto del frame.
2. Prediccion simple de pelota por velocidad.
3. Defender arco con posicionamiento limitado en Y.
4. En ataque, aproximar por detras de pelota para mejor empuje al arco rival.

## Partido Sugerido

Terminal A:

```bash
python runner.py yellow pro
```

Terminal B:

```bash
python runner.py blue press
```

## Criterios de Evaluacion Rapida

- Fluidez: menos oscilaciones y bloqueos que `follow`.
- Defensa: el ultimo hombre no abandona zona critica.
- Ataque: el delantero busca alinearse con la direccion al arco.
- Transiciones: cambios entre ataque y defensa en menos de 1 segundo visual.

## Nota de Licencia

La implementacion de este repositorio es original. Solo se reutilizaron ideas generales ampliamente usadas en robotica de futbol.
