# ?? Damas Game (Checkers) - IA Laboratory Engine v3.0

Esta secci¨®n del repositorio alberga el desarrollo de un motor interactivo avanzado para el juego de **Damas (Checkers)** en Python utilizando `PyQt6`. Dise?ado bajo un enfoque de ingenier¨ªa de software estructurado, el proyecto ha evolucionado de un tablero interactivo base a un simulador que cumple de forma estricta con reglamentos de alta competencia internacional (Damas Internacionales / Espa?olas), incorporando sistemas as¨ªncronos de tiempo real, ¨¢rbitro de reglas din¨¢micas y un motor de Inteligencia Artificial basado en **Minimax con Poda Alfa-Beta**.

---

## ?? Hitos de Ingenier¨ªa y Reglas Consolidadas

El motor gr¨¢fico y l¨®gico de control se encuentra actualmente compilando al 100% de forma estable en PyCharm y gestiona las siguientes f¨ªsicas avanzadas:

### 1. Sistema Gr¨¢fico Vectorial y Panel de Control (`v1.1 - v2.7`)
* **Lienzo de 8x8 Estilizado:** Renderizado mediante `QPainter` en un lienzo fijo de 400x400 p¨ªxeles con resaltado din¨¢mico de movimientos v¨¢lidos (verde) y selecci¨®n de penalizaciones t¨¢cticas (magenta/rosa).
* **Panel de M¨¦tricas y Reglas Configurables:** M¨®dulo lateral derecho (`#111`) de 175 p¨ªxeles que despliega contadores exactos de bajas (`0 / 12`), selector de **3 Niveles de Dificultad para la IA (`L1`, `L2`, `L3`)** y **4 checkboxes independientes** para activar/desactivar *Forzar Captura* y *Soplado / Boba* tanto para el Humano como para el BOT.

### 2. Rayos Vectoriales de la Reina Voladora (`v1.5`)
* Rompiendo la limitaci¨®n del rango fijo de una casilla, las **Reinas (Valor 3 para rojas, 4 para blancas)** lanzan un rayo continuo en las 4 direcciones diagonales.
* Permite desplazamientos libres a larga distancia (Acecho) y **capturas de largo alcance**, barriendo de forma din¨¢mica cualquier pieza enemiga intermedia cruzada en el vector.

### 3. Capturas M¨²ltiples Encadenadas y Coronaci¨®n Pasiva (`v1.5`)
* **Bloqueo de Interfaz en Combos:** Tras ejecutar un salto, si la pieza cuenta con m¨¢s capturas viables, el motor congela el cambio de turno y obliga a la misma ficha a continuar la cadena.
* **Regla Estricta de No-Retorno:** Bloquea el vector inverso de procedencia para evitar regresar por el propio camino o capturar la misma pieza dos veces.
* **Nacimiento Pasivo de Reina:** Al tocar la fila base rival (`0` para blancas, `7` para rojas), la ficha se corona con insignia dorada (`K`) y concluye el turno actual, activando su rango extendido en la siguiente jugada.

### 4. Ley de M¨¢xima Captura y Soplado Selectivo Sim¨¦trico (`v2.5 - v3.0`)
* **Foto Pre-Movimiento (Arquitectura Inmutable):** Antes de alterar la matriz f¨ªsica, el motor toma un *snapshot* anal¨ªtico para calcular el peso m¨¢ximo global de captura disponible, eliminando falsos positivos.
* **Reloj de Oportunidad y Castigo As¨ªncrono:** Si un combo queda inconcluso tras 3 segundos (`QTimer`), se detona una alerta visual de 2 segundos y se elimina la ficha infractora.
* **Desempate Estrat¨¦gico por Soplado:** Si un jugador omite comer, el ¨¢rbitro elimina autom¨¢ticamente la ficha que ten¨ªa el mayor peso de captura. Si **dos o m¨¢s piezas infractoras empatan en peso m¨¢ximo**:
  * **Contra el BOT:** El juego se pausa, resalta en rosa (`#FF0080`) las fichas infractoras del BOT y **el Humano elige con un clic** cu¨¢l eliminarle a conveniencia.
  * **Contra el Humano:** El BOT eval¨²a t¨¢cticamente las piezas infractoras del jugador y elimina la m¨¢s peligrosa (priorizando Reinas o peones avanzados).

### 5. Motor de Inteligencia Artificial Maestra (`v2.7 - v3.0`)
* **Universo Fantasma (`copy.deepcopy`):** La IA simula jugadas en matrices completamente aisladas de la interfaz real, blindada con un **Sem¨¢foro de Turno (`bot_esta_moviendo`)** para evitar colisiones de `QTimer`.
* **Minimax con Poda Alfa-Beta (Nivel 3):** Evaluador heur¨ªstico posicional que calcula:
  * Ventaja material asim¨¦trica (Peones vs. Reinas) y coronaci¨®n virtual en el ¨¢rbol de b¨²squeda.
  * Control del centro del tablero, avance ofensivo y escudo en fila base.
  * **Im¨¢n de Caza en Finales:** C¨¢lculo de distancia Manhattan en finales cerrados para acorralar al rival.
  * **Simulaci¨®n de Soplado:** La IA predice dentro de su ¨¢rbol mental la p¨¦rdida de fichas si decide omitir una captura obligatoria.
  * **Calibraci¨®n Psicol¨®gica Din¨¢mica:** El BOT ajusta sus propias reglas t¨¢cticas en tiempo real seg¨²n vaya ganando o en desventaja material.

### 6. ¨¢rbitro de Cierre y Leyes de Empate / Tablas (`v2.8 - v3.0`)
* **Regla de los 30 Movimientos:** Declara **Tablas** autom¨¢ticamente si transcurren 30 turnos consecutivos de Reinas sin capturas ni avances de pe¨®n (mostrando el reloj en la barra de estado).
* **Triple Repetici¨®n:** Registra la huella de cada estado del tablero y declara empate si una misma posici¨®n se repite 3 veces.
* **Bloqueo (Ahogado):** Detecta autom¨¢ticamente la derrota por falta de movimientos legales o empate por bloqueo mutuo.

---

## ?? Requisitos y Ejecuci¨®n

1. **Instala la dependencia gr¨¢fica base:**
   ```bash
   pip install PyQt6
   ```

2. **Ejecuta el juego desde tu terminal o IDE (PyCharm):**
   ```bash
   python "DamasGame(Checkers).py"
   ```

3. **Operaci¨®n b¨¢sica:**
   * Selecciona el nivel de dificultad del BOT (`L1`, `L2` o `L3`) y ajusta las reglas en el panel derecho antes de iniciar tu jugada.
   * Haz clic sobre una pieza blanca para iluminar sus destinos v¨¢lidos en verde.
   * Si el BOT comete una infracci¨®n de captura m¨²ltiple con empate de fichas, haz clic directamente sobre la ficha del BOT resaltada en rosa para eliminarla.

---

## ?? Metodolog¨ªa de Co-Creaci¨®n

Este software fue dise?ado y refinado bajo una metodolog¨ªa rigurosa de **Pair Programming**. El autor actu¨® como director estrat¨¦gico del proyecto, probando el motor en tiempo real mediante partidas en caliente, dise?ando escenarios t¨¢cticos l¨ªmite y definiendo las reglas de arbitraje interactivo. La IA oper¨® como copiloto t¨¦cnico encarg¨¢ndose de la arquitectura inmutable con `deepcopy`, el ¨¢rbol de b¨²squeda Minimax con poda Alfa-Beta y la sincronizaci¨®n de estados as¨ªncronos en PyQt6.
