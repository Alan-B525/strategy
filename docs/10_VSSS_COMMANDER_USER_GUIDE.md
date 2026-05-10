# 10 - Tutorial: Dominando el VSSS Commander

> **Lo que aprenderás:** Cómo usar el sistema de desafíos para evaluar tu código con métricas de ingeniería reales.
> **Prerrequisitos:** Tener instalado el simulador FiraSim y el entorno de Python.
> **Tiempo estimado:** 25 minutos | **Nivel:** Iniciado

---

## 1. El Concepto: El Ciclo del Ingeniero
En la robótica profesional, no basta con que el robot "se mueva". Necesitamos que sea **estable, eficiente y táctico**. VSSS Commander te permite medir esto mediante un ciclo de 3 pasos:
1.  **Desafío**: Compites contra un rival de nivel conocido.
2.  **Diagnóstico**: Analizas las gráficas de estabilidad y posesión.
3.  **Iteración**: Ajustas tu código y vuelves a empezar.

---

## 2. Lanzando un Desafío (El Backend)

El archivo `core/evaluator.py` es el encargado de arbitrar el partido y recolectar los datos.

### Cómo ejecutarlo:
Abre una terminal en la raíz del proyecto y escribe:
```bash
python core/evaluator.py --level 1 --strategy follow --duration 60
```

### Explicación de los parámetros:
-   `--level 1`: Elige al primer jefe (El Centinela). Hay del 1 al 5.
-   `--strategy follow`: Indica qué estrategia de **tu carpeta** quieres probar.
-   `--duration 60`: El partido durará 60 segundos.

**¿Qué pasará?**
Verás que se abren automáticamente los procesos y en la consola aparecerá un marcador en tiempo real. Al terminar, se generará un archivo llamado `session_metrics.json`.

---

## 3. Visualización en Tiempo Real (El Dashboard)

Para ver las gráficas bonitas y el radar de performance mientras juegas, usaremos el Dashboard de React.

### Configuración inicial (Solo la primera vez):
1.  Abre una terminal nueva y ve a la carpeta del dashboard:
    ```bash
    cd tools/vsss-commander/dashboard
    npm install
    ```

### Cómo correr el Dashboard:
1.  Escribe en la terminal:
    ```bash
    npm run dev
    ```
2.  Haz click en el link que aparece (normalmente `http://localhost:5173`).
3.  **¡Importante!**: Mantén esta pestaña abierta mientras corres el evaluador de Python del paso anterior. El dashboard detectará automáticamente los cambios en los datos.

---

## 4. Interpretando el Reporte de Ingeniería

Al finalizar el partido, abre el Dashboard o el archivo `session_metrics.json`. Fíjate en estos 3 indicadores clave:

### A. Stability Score (Estabilidad)
-   **90-100%**: Control perfecto. El robot fluye.
-   **< 70%**: El robot está vibrando (jitter). 
-   **Solución**: Baja el valor de `Kp` en `skills/basic_movement.py`.

### B. Tactical Possession (Posesión)
-   Mide cuánto tiempo estuvo la pelota en el campo rival. Si es bajo, tu robot es muy defensivo o no llega a tiempo a los rebotes.

### C. Motor Stress (Estrés de Motores)
-   Indica qué tanto estás "castigando" a los motores reales con aceleraciones bruscas. Un buen ingeniero busca la máxima velocidad con el mínimo estrés.

---

## 5. Reto: Sube de Nivel
1.  Vence al **Nivel 1** con un `stability_score` mayor a 85.
2.  Intenta el **Nivel 2 (El Muro)**. Verás que este jefe no se mueve, pero cubre el arco perfectamente. Aquí tendrás que investigar la guía de **[Geometría VSSS](../concepts/GEOMETRY_FOR_SOCCER.md)** para aprender a rodear la pelota antes de patear.

---

## Solución de Problemas

┌──────────────────────────┬─────────────────────────────┬────────────────────────────────┐
│ Error                    │ Causa                       │ Solución                       │
├──────────────────────────┼─────────────────────────────┼────────────────────────────────┤
│ `npm` no se reconoce     │ No tienes Node.js instalado │ Instálalo desde nodejs.org     │
├──────────────────────────┼─────────────────────────────┼────────────────────────────────┤
│ Los robots no se mueven  │ FiraSim no está en 'Play'   │ Pulsa el botón azul en FiraSim │
├──────────────────────────┼─────────────────────────────┼────────────────────────────────┤
│ Error de Protobuf        │ Dependencias desactualizadas│ `pip install -r requirements.txt`│
└──────────────────────────┴─────────────────────────────┴────────────────────────────────┘

---

**¿Listo para la primera medalla?** Ejecuta tu primer desafío y mira cómo cobran vida tus datos.
