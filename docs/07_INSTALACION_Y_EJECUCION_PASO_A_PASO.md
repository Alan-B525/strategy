# 07 - Guía de Instalación y Ejecución Paso a Paso

Esta guía detalla el proceso completo para configurar el entorno de estrategias VSSS (Very Small Size Soccer) desde cero en un sistema Linux (Ubuntu/Debian).

## 1. Requisitos del Sistema

Instala las dependencias necesarias para compilar el simulador y manejar Python:

```bash
sudo apt update
sudo apt install git build-essential cmake qtbase5-dev libqt5opengl5-dev libgl1-mesa-dev libglu1-mesa-dev libprotobuf-dev protobuf-compiler
```

## 2. Instalación del Simulador (FiraSim)

Si aún no tienes el simulador, descárgalo y compílalo fuera de la carpeta de este proyecto:

```bash
cd ~
git clone https://github.com/VSSSLeague/FIRASim.git
cd FIRASim
mkdir build && cd build
cmake ..
make -j$(nproc)
```

**Ejecución:** `./bin/FIRASim`

> **Tip de Productividad:** Puedes crear un alias en tu `~/.bashrc` para ejecutar el simulador desde cualquier lugar:
> ```bash
> echo "alias firasim='~/FIRASim/bin/FIRASim'" >> ~/.bashrc && source ~/.bashrc
> ```
> Ahora solo escribe `firasim` en la terminal.

*Nota: Asegúrate de que en la configuración de red del simulador el puerto de visión sea `10002` y el de comandos `20011`.*

## 3. Configuración del Repositorio de Estrategia

Clona este repositorio y entra en él:

```bash
cd ~/vsss_robotics/strategy
```

## 4. Entorno Virtual de Python

Configura el entorno para gestionar las librerías:

```bash
# Crear el entorno
python3 -m venv venv

# Activarlo
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

## 5. Verificación de Comunicación (Smoke Tests)

Con FiraSim abierto y la simulación corriendo (botón Play activo):

1. **Prueba de Visión:**
   ```bash
   python scripts/smoke_vision.py
   ```
   Debe mostrar la posición de la pelota y cantidad de robots detectados.

2. **Prueba de Comandos:**
   ```bash
   python scripts/smoke_command.py
   ```
   Los robots deben realizar un movimiento breve en la simulación.

## 6. Ejecución de Estrategias

Usa `runner.py` para lanzar las estrategias. Se recomienda abrir dos terminales para un partido completo:

* **Terminal 1 (Equipo Amarillo):**
  ```bash
  source venv/bin/activate
  python runner.py yellow pro
  ```

* **Terminal 2 (Equipo Azul):**
  ```bash
  source venv/bin/activate
  python runner.py blue press
  ```

### Estrategias Disponibles:
- `follow`: Seguimiento simple de pelota.
- `roles`: Asignación de Portero, Defensa y Delantero.
- `attack`: Agresiva de ataque/defensa.
- `pro`: Control territorial (Recomendada).
- `press`: Presión alta y contraataque (Recomendada).
- `layered`: Sistema por capas.

## Solución de Problemas

- **Robots estáticos:** Verifica que FiraSim escuche en `127.0.0.1` puerto `20011`.
- **Sin datos de visión:** El runner usa Multicast (`224.0.0.1`). Si no funciona, verifica tu firewall (`sudo ufw status`) o intenta configurar `VISION_IP=127.0.0.1` en tus variables de entorno.
- **Error Protobuf:** Asegúrate de que el `venv` esté activo y las dependencias instaladas.
