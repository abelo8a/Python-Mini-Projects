# 🏁 Damas Game (Checkers) - IA Laboratory Engine v3.2

Esta sección del repositorio alberga el desarrollo de un motor interactivo avanzado para el juego de **Damas (Checkers)** en Python utilizando `PyQt6`. Diseñado bajo un enfoque de ingeniería de software estructurado, el proyecto ha evolucionado de un tablero interactivo base a un simulador que cumple de forma estricta con reglamentos de alta competencia internacional (Damas Internacionales / Españolas), incorporando sistemas asíncronos de tiempo real, árbitro de reglas dinámicas, aprendizaje experiencial y un motor de Inteligencia Artificial basado en **Minimax con Poda Alfa-Beta**.

---

## 🚀 Hitos de Ingeniería y Reglas Consolidadas

El motor gráfico y lógico de control se encuentra actualmente compilando al 100% de forma estable en PyCharm y gestiona las siguientes físicas avanzadas:

### 1. Sistema Gráfico Vectorial, Panel Analítico y Depuración (`v1.1 - v3.1`)
* **Lienzo de 8x8 Estilizado:** Renderizado mediante `QPainter` en un lienzo fijo de 400x400 píxeles con resaltado dinámico de movimientos válidos (verde), selección de penalizaciones tácticas (rosa) y advertencias de soplado (morado neón).
* **Panel de Métricas y Reglas Configurables:** Módulo lateral derecho (`#111`) de 175 píxeles que despliega contadores exactos de bajas (`0 / 12`), selector de **3 Niveles de Dificultad para la IA (`L1`, `L2`, `L3`)** y **4 checkboxes independientes** para activar/desactivar *Forzar Captura* y *Soplado / Boba* tanto para el Humano como para el BOT.
* **Historial y Retroceso en Caliente (`↩ DESHACER`):** Pila de instantáneas (`pila_deshacer`) que guarda el estado completo de la matriz, el reloj de tablas y la memoria antes de cada movimiento, permitiendo retroceder turnos completos para análisis táctico y depuración.

### 2. Rayos Vectoriales de la Reina Voladora (`v1.5`)
* Rompiendo la limitación del rango fijo de una casilla, las **Reinas (Valor 3 para rojas, 4 para blancas)** lanzan un rayo continuo en las 4 direcciones diagonales.
* Permite desplazamientos libres a larga distancia (Acecho) y **capturas de largo alcance**, barriendo de forma dinámica cualquier pieza enemiga intermedia cruzada en el vector.

### 3. Capturas Múltiples Encadenadas y Coronación Pasiva (`v1.5`)
* **Bloqueo de Interfaz en Combos:** Tras ejecutar un salto, si la pieza cuenta con más capturas viables, el motor congela el cambio de turno y obliga a la misma ficha a continuar la cadena.
* **Regla Estricta de No-Retorno:** Bloquea el vector inverso de procedencia para evitar regresar por el propio camino o capturar la misma pieza dos veces.
* **Nacimiento Pasivo de Reina:** Al tocar la fila base rival (`0` para blancas, `7` para rojas), la ficha se corona con insignia dorada (`K`) y concluye el turno actual, activando su rango extendido en la siguiente jugada.

### 4. Ley de Máxima Captura y Soplado Selectivo con Advertencia Visual (`v2.5 - v3.2`)
* **Foto Pre-Movimiento (Arquitectura Inmutable):** Antes de alterar la matriz física, el motor toma un *snapshot* analítico para calcular el peso máximo global de captura disponible, eliminando falsos positivos.
* **Advertencia Visual Morada de 3 Segundos (`v3.2`):** Antes de eliminar cualquier ficha penalizada por omitir una captura obligatoria o una ruta de mayor peso, el motor congela el cambio de turno y hace parpadear la ficha infractora en **morado neón (`#9D00FF` / `#B026FF`) durante 3 segundos** junto con el diagnóstico exacto en la barra de estado.
* **Desempate Estratégico por Soplado (`v3.0`):** Si **dos o más piezas infractoras empatan en peso máximo**:
  * **Contra el BOT:** El juego se pausa, resalta en rosa (`#FF0080`) las fichas infractoras del BOT y **el Humano elige con un clic** cuál eliminarle a conveniencia.
  * **Contra el Humano:** El BOT evalúa tácticamente las piezas infractoras del jugador y elimina la más peligrosa (priorizando Reinas o peones avanzados).

### 5. Motor de Inteligencia Artificial Maestra y Aprendizaje Persistente (`v2.7 - v3.1`)
* **Universo Fantasma (`copy.deepcopy`):** La IA simula jugadas en matrices completamente aisladas de la interfaz real, blindada con un **Semáforo de Turno (`bot_esta_moviendo`)** para evitar colisiones de `QTimer`.
* **Minimax con Poda Alfa-Beta y Combos Atómicos (`v3.1`):**
  * **Simulación de Cadenas Completas:** El generador recursivo (`explorar_cadenas_captura`) construye rutas completas de 2, 3 o más saltos como una jugada atómica en el árbol de búsqueda y las ejecuta paso a paso en pantalla cada `600ms`.
  * **Evaluación Posicional Agresiva:** Calcula ventaja material asimétrica, coronación virtual, control del centro, escudo en fila base e **Imán de Caza en Finales** (distancia Manhattan).
  * **Simulación de Soplado y Calibración Psicológica:** La IA predice la pérdida de fichas si omite capturas obligatorias y ajusta sus propias reglas tácticas según el marcador.
* **Aprendizaje Experiencial Persistente (`cerebro_bot.json`):** Al concluir cada partida, el BOT actualiza una tabla de pesos en formato JSON (`+1.0` victoria, `-1.0` derrota, `0.0` tablas) para recordar las formaciones y trampas del jugador humano en futuras partidas.

### 6. Árbitro de Cierre y Leyes de Empate / Tablas (`v2.8 - v3.0`)
* **Regla de los 30 Movimientos:** Declara **Tablas** automáticamente si transcurren 30 turnos consecutivos de Reinas sin capturas ni avances de peón (mostrando el reloj en la barra de estado).
* **Triple Repetición:** Registra la huella de cada estado del tablero y declara empate si una misma posición se repite 3 veces.
* **Bloqueo (Ahogado):** Detecta automáticamente la derrota por falta de movimientos legales o empate por bloqueo mutuo.

---

## 📋 Requisitos y Ejecución

1. **Instala la dependencia gráfica base:**
   ```bash
   pip install PyQt6
   ```

2. **Ejecuta el juego desde tu terminal o IDE (PyCharm):**
   ```bash
   python "DamasGame(Checkers).py"
   ```

3. **Operación básica:**
   * Selecciona el nivel de dificultad del BOT (`L1`, `L2` o `L3`) y ajusta las reglas en el panel derecho antes de iniciar tu jugada.
   * Haz clic sobre una pieza blanca para iluminar sus destinos válidos en verde.
   * Si cometes o el BOT comete una omisión de máxima captura, observa el parpadeo morado de 3 segundos que identifica la ficha penalizada (o haz clic sobre las fichas rosas del BOT si hay empate de infracción).
   * Usa el botón **`↩ DESHACER`** en el panel derecho en cualquier momento para retroceder un turno completo.

---

## 🤝 Metodología de Co-Creación

Este software fue diseñado y refinado bajo una metodología rigurosa de **Pair Programming**. El autor actuó como director estratégico del proyecto, probando el motor en tiempo real mediante partidas en caliente, diseñando escenarios tácticos límite y definiendo las reglas de arbitraje interactivo. La IA operó como copiloto técnico encargándose de la arquitectura inmutable con `deepcopy`, el árbol de búsqueda Minimax con combos atómicos y aprendizaje persistente, y la sincronización de estados asíncronos en PyQt6.
