# 03 - Setup de FiraSim y Pruebas

## Verificacion Inicial

1. Confirmar que FiraSim esta ejecutando.
2. Verificar que los puertos no estan bloqueados:

```bash
ss -lun | grep -E '10002|20011'
```

## Prueba Manual

Terminal A:

```bash
python runner.py yellow follow
```

Terminal B:

```bash
python runner.py blue attack
```

Resultado esperado:

- Aparecen mensajes de debug cada ~1 segundo.
- Los robots reciben movimiento continuo.

## Smoke Tests

Con FiraSim activo:

```bash
python scripts/smoke_vision.py
python scripts/smoke_command.py
```

## Criterios de Exito

- Se reciben paquetes de vision validos.
- Se envian comandos sin excepciones.
- Robots amarillos y azules responden en simulacion.

## Troubleshooting

- Si no llegan datos de vision:
  - Revisar IP/puerto en `runner.py`.
  - Confirmar que FiraSim envia vision en `127.0.0.1:10002`.
- Si no hay movimiento:
  - Revisar que no falle el parseo protobuf.
  - Revisar que `calculate_commands` retorne comandos.
