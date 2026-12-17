# 🏁 Damas Game (Checkers) - IA Laboratory Engine v3.0

Esta sección del repositorio alberga el desarrollo de un motor interactivo avanzado para el juego de **Damas (Checkers)** en Python utilizando `PyQt6`. Diseñado bajo un enfoque de ingeniería de software estructurado, el proyecto ha evolucionado de un tablero interactivo base a un simulador que cumple de forma estricta con reglamentos de alta competencia internacional (Damas Internacionales / Españolas), incorporando sistemas asíncronos de tiempo real, árbitro de reglas dinámicas y un motor de Inteligencia Artificial basado en **Minimax con Poda Alfa-Beta**.

---

## 🚀 Hitos de Ingeniería y Reglas Consolidadas

El motor gráfico y lógico de control se encuentra actualmente compilando al 100% de forma estable en PyCharm y gestiona las siguientes físicas avanzadas:

### 1. Sistema Gráfico Vectorial y Panel de Control (`v1.1 - v2.7`)
* **Lienzo de 8x8 Estilizado:** Renderizado mediante `QPainter` en un lienzo fijo de 400x400 píxeles con resaltado dinámico de movimientos válidos (verde) y selección de penalizaciones tácticas (magenta/rosa).
* **Panel de Métricas y Reglas Configurables:** Módulo lateral derecho (`#111`) de 175 píxeles que despliega contadores exactos de bajas (`0 / 12`), selector de **3 Niveles de Dificultad para la IA (`L1`, `L2`, `L3`)** y **4 checkboxes independientes** para activar/desactivar *Forzar Captura* y *Soplado / Boba* tanto para el Humano como para el BOT.

### 2. Rayos Vectoriales de la Reina Voladora (`v1.5`)
* Rompiendo la limitación del rango fijo de una casilla, las **Reinas (Valor 3 para rojas, 4 para blancas)** lanzan un rayo continuo en las 4 direcciones diagonales.
* Permite desplazamientos libres a larga distancia (Acecho) y **capturas de largo alcance**, barriendo de forma dinámica cualquier pieza enemiga intermedia cruzada en el vector.

### 3. Capturas Múltiples Encadenadas y Coronación Pasiva (`v1.5`)
* **Bloqueo de Interfaz en Combos:** Tras ejecutar un salto, si la pieza cuenta con más capturas viables, el motor congela el cambio de turno y obliga a la misma ficha a continuar la cadena.
* **Regla Estricta de No-Retorno:** Bloquea el vector inverso de procedencia para evitar regresar por el propio camino o capturar la misma pieza dos veces.
* **Nacimiento Pasivo de Reina:** Al tocar la fila base rival (`0` para blancas, `7` para rojas), la ficha se corona con insignia dorada (`K`) y concluye el turno actual, activando su rango extendido en la siguiente jugada.

### 4. Ley de Máxima Captura y Soplado Selectivo Simétrico (`v2.5 - v3.0`)
* **Foto Pre-Movimiento (Arquitectura Inmutable):** Antes de alterar la matriz física, el motor toma un *snapshot* analítico para calcular el peso máximo global de captura disponible, eliminando falsos positivos.
* **Reloj de Oportunidad y Castigo Asíncrono:** Si un combo queda inconcluso tras 3 segundos (`QTimer`), se detona una alerta visual de 2 segundos y se elimina la ficha infractora.
* **Desempate Estratégico por Soplado:** Si un jugador omite comer, el árbitro elimina automáticamente la ficha que tenía el mayor peso de captura. Si **dos o más piezas infractoras empatan en peso máximo**:
  * **Contra el BOT:** El juego se pausa, resalta en rosa (`#FF0080`) las fichas infractoras del BOT y **el Humano elige con un clic** cuál eliminarle a conveniencia.
  * **Contra el Humano:** El BOT evalúa tácticamente las piezas infractoras del jugador y elimina la más peligrosa (priorizando Reinas o peones avanzados).

### 5. Motor de Inteligencia Artificial Maestra (`v2.7 - v3.0`)
* **Universo Fantasma (`copy.deepcopy`):** La IA simula jugadas en matrices completamente aisladas de la interfaz real, blindada con un **Semáforo de Turno (`bot_esta_moviendo`)** para evitar colisiones de `QTimer`.
* **Minimax con Poda Alfa-Beta (Nivel 3):** Evaluador heurístico posicional que calcula:
  * Ventaja material asimétrica (Peones vs. Reinas) y coronación virtual en el árbol de búsqueda.
  * Control del centro del tablero, avance ofensivo y escudo en fila base.
  * **Imán de Caza en Finales:** Cálculo de distancia Manhattan en finales cerrados para acorralar al rival.
  * **Simulación de Soplado:** La IA predice dentro de su árbol mental la pérdida de fichas si decide omitir una captura obligatoria.
  * **Calibración Psicológica Dinámica:** El BOT ajusta sus propias reglas tácticas en tiempo real según vaya ganando o en desventaja material.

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
   * Si el BOT comete una infracción de captura múltiple con empate de fichas, haz clic directamente sobre la ficha del BOT resaltada en rosa para eliminarla.

---

## 🤝 Metodología de Co-Creación

Este software fue diseñado y refinado bajo una metodología rigurosa de **Pair Programming**. El autor actuó como director estratégico del proyecto, probando el motor en tiempo real mediante partidas en caliente, diseñando escenarios tácticos límite y definiendo las reglas de arbitraje interactivo. La IA operó como copiloto técnico encargándose de la arquitectura inmutable con `deepcopy`, el árbol de búsqueda Minimax con poda Alfa-Beta y la sincronización de estados asíncronos en PyQt6.
