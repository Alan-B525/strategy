# 09 - Guía Definitiva: VSSS en Windows con WSL2

---

## 🗺️ Mapa del Camino
1.  **Instalar el cerebro (Linux)**: Usaremos WSL2 para tener Ubuntu dentro de Windows.
2.  **Configurar el taller (VS Code)**: Conectaremos VS Code a Linux.
3.  **Instalar el simulador (FiraSim)**: Donde ocurre la magia del fútbol.
4.  **Preparar el código (Python)**: Configurar las estrategias de este repo.

---

## 1. Instalar Linux (WSL2) en Windows

**¿Por qué?** Porque casi todas las herramientas de robótica (como FiraSim) están diseñadas para Linux. WSL2 nos da lo mejor de ambos mundos.

### Pasos:
1.  Busca "PowerShell" en tu menú de inicio, dale click derecho y elige **"Ejecutar como Administrador"**.
2.  Escribe este comando y presiona Enter:
    ```powershell
    wsl --install
    ```
3.  **Espera:** Windows descargará e instalará Ubuntu.
4.  **Reinicia tu PC:** Este paso es obligatorio.
5.  **Al volver:** Se abrirá una ventana negra sola. Te pedirá:
    -   **Enter new UNIX username**: Escribe tu nombre en minúsculas y sin espacios (ej: `robotica_user`).
    -   **New password**: Escribe una contraseña. **OJO:** No se verá nada mientras escribes (es por seguridad), pero sí está escribiendo. Presiona Enter.
6.  **¡Listo!** Ya estás dentro de Linux. Verás algo como `usuario@PC:~$`.

---

## 2. Configurar VS Code para Linux

**¿Por qué?** Queremos escribir código en la ventana bonita de Windows, pero que ese código se ejecute dentro de Linux.

### Pasos:
1.  Descarga e instala **[Visual Studio Code](https://code.visualstudio.com/)** en Windows si no lo tienes.
2.  Abre VS Code y ve al botón de **Extensiones** (un icono de cuadritos en la izquierda o presiona `Ctrl+Shift+X`).
3.  Busca e instala:
    -   **WSL**: Es la más importante. Permite a VS Code entrar en Linux.
    -   **Python**: Para que te ayude con el código de las estrategias.
4.  **Cómo abrir el proyecto**:
    -   Abre tu terminal de Ubuntu (búscala en el inicio como "Ubuntu").
    -   Escribe: `code .`
    -   VS Code se abrirá en Windows, pero fíjate abajo a la izquierda: verás una barrita azul que dice **WSL: Ubuntu**. ¡Ya estás conectado!

---

## 3. Instalar FiraSim (El Simulador)

Vamos a instalar las librerías necesarias para que el simulador funcione.

### Pasos (en la terminal de Ubuntu/WSL):
1.  **Actualiza tu sistema:**
    ```bash
    sudo apt update && sudo apt upgrade -y
    ```
2.  **Instala las herramientas de construcción:**
    (Copia y pega todo esto en la terminal de Ubuntu)
    ```bash
    sudo apt install git build-essential cmake qtbase5-dev libqt5opengl5-dev libgl1-mesa-dev libglu1-mesa-dev libprotobuf-dev protobuf-compiler -y
    ```
3.  **Descarga y compila FiraSim:**
    ```bash
    cd ~
    git clone https://github.com/VSSSLeague/FIRASim.git
    cd FIRASim
    mkdir build && cd build
    cmake ..
    make -j$(nproc)
    ```
    *Esto puede tardar unos minutos. Si llega al 100%, ¡eres un campeón!*

4.  **Prueba el simulador:**
    ```bash
    ./bin/FIRASim
    ```
    -   **Si tienes Windows 11:** Se abrirá una ventana con la cancha.
    -   **Si tienes Windows 10:** Si no abre, revisa la sección de "Solución de Problemas" al final.

---

## 4. Configurar este Repositorio

Ahora vamos a preparar el código de este repositorio para que hable con el simulador.

### Pasos (en la terminal de Ubuntu/WSL):
1.  **Clona este repo (si no lo has hecho):**
    ```bash
    cd ~
    git clone https://github.com/tu-usuario/vsss_robotics.git
    cd vsss_robotics/strategy
    ```
2.  **Crea el entorno virtual (VENV):**
    *Esto es para que las librerías de este proyecto no se mezclen con otras.*
    ```bash
    sudo apt install python3-venv -y  # Instala la herramienta si no está
    python3 -m venv venv
    source venv/bin/activate
    ```
3.  **Instala las librerías de Python:**
    ```bash
    pip install -r requirements.txt
    ```

---

## ⚡ Truco de Velocidad: Crear un Alias

Para no tener que escribir rutas largas, vamos a crear un "atajo" (alias) para que solo escribiendo `firasim` en cualquier carpeta se abra el simulador.

1.  En tu terminal de Ubuntu, abre tu archivo de configuración:
    ```bash
    nano ~/.bashrc
    ```
2.  Baja hasta el final del archivo con las flechas del teclado y pega esta línea:
    ```bash
    alias firasim='~/FIRASim/bin/FIRASim'
    ```
3.  Presiona `Ctrl+O` para guardar, luego `Enter`, y `Ctrl+X` para salir.
4.  Para que Linux aprenda el nuevo truco, escribe:
    ```bash
    source ~/.bashrc
    ```

**¡Listo!** Ahora, en cualquier terminal nueva, solo escribe `firasim` y el simulador abrirá solo.

---

## 5. ¡A Jugar! (Cómo Probar Todo)

Para ver el sistema funcionando, necesitas tener **3 terminales** abiertas (puedes usar las pestañas de VS Code):

### Terminal 1: El Simulador
```bash
cd ~/FIRASim/build
./bin/FIRASim
```
*IMPORTANTE:* Haz click en el botón **Play** (el triángulo azul) en la ventana del simulador.

### Terminal 2: El Runner (Tu lógica)
Aquí ejecutaremos la estrategia para el equipo amarillo:
```bash
cd ~/vsss_robotics/strategy
source venv/bin/activate
python core/runner.py yellow pro
```

### Terminal 3: El Rival (Para que no sea aburrido)
Aquí ejecutaremos otra estrategia para el equipo azul:
```bash
cd ~/vsss_robotics/strategy
source venv/bin/activate
python core/runner.py blue press
```

---

## 💡 Tips de Supervivencia

1.  **¿Dónde están mis archivos?** Abre una carpeta en Windows y en la barra de arriba escribe: `\\wsl$\Ubuntu\home`. Ahí verás tu carpeta de usuario.
2.  **No cierres la terminal:** Si cierras la terminal de Linux, se apaga lo que estés corriendo.
3.  **Usa la terminal de VS Code:** Presiona ``Ctrl+` `` (la tecla al lado del 1) dentro de VS Code para abrir una terminal que ya está dentro de Linux.

---

## 🛠️ Solución de Problemas (FAQ)

-   **"No abre la ventana de FiraSim (Windows 10)":** Windows 10 no siempre soporta ventanas de Linux directo. Necesitas un programa llamado [VcXsrv](https://sourceforge.net/projects/vcxsrv/). Instálalo, ábrelo con la opción "Disable access control" marcada y en Ubuntu escribe: `export DISPLAY=$(route.exe print | grep 0.0.0.0 | head -1 | awk '{print $4}'):0.0`.
-   **"Command 'python3' not found":** Escribe `sudo apt install python3`.
-   **"Los robots no se mueven":** ¿Le diste al botón **Play** en el simulador? Es el error más común.
-   **"Error de Protobuf":** Asegúrate de haber hecho `pip install -r requirements.txt` dentro del `venv`.

---

**¡Felicidades!** Ahora eres oficialmente un desarrollador de robótica en Windows. Sigue con los **[Laboratorios Prácticos](../08_LABS_HANDS_ON.md)** para empezar a programar tus tácticas.
