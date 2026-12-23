import sys
import copy
import traceback
import faulthandler
import random
import json
import os
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QStatusBar, QLabel, QMenuBar, QPushButton, QCheckBox
from PyQt6.QtCore import Qt, QPoint, QTimer
# CORREGIDO: Se a?ade QFont a las importaciones de QtGui
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

# Habilita el manejador de fallos para imprimir la pila antes de colapsar
faulthandler.enable()

def hook_de_excepcion(tipo, valor, tb):
    """Captura errores de Qt antes del colapso del sistema."""
    mensaje = "".join(traceback.format_exception(tipo, valor, tb))
    print(mensaje)
    # Guarda el error en un archivo por si la consola se cierra muy r芍pido
    with open("error_critico.txt", "w") as f:
        f.write(mensaje)
    sys.__excepthook__(tipo, valor, tb)

sys.excepthook = hook_de_excepcion

class TableroDamas(QWidget):
    def __init__(self, main_window):
        super().__init__(main_window.central_widget)
        self.main_window = main_window
        self.setGeometry(0, 0, 400, 400)
        self.setMouseTracking(True)

    def mousePressEvent(self, event):

        # --- INTERCEPTOR DE SOPLADO SELECTIVO AL BOT ---
        if self.main_window.game_active and self.main_window.esperando_eleccion_soplado:
            box_size = 50
            col = int(event.position().x() // box_size)
            fila = int(event.position().y() // box_size)
            if (fila, col) in self.main_window.candidatos_soplado_bot:
                self.main_window.MyBoard[fila][col] = 0
                self.main_window.actualizar_contadores_interfaz()
                self.main_window.esperando_eleccion_soplado = False
                self.main_window.candidatos_soplado_bot.clear()
                self.main_window.status_bar.showMessage(f"?? ?SOPLADO T芍CTICO! Eliminaste la ficha del BOT en ({fila}, {col}).")
                self.update()
                if self.main_window.datos_cierre_turno_bot:
                    fd, cd, val_bot = self.main_window.datos_cierre_turno_bot
                    self.main_window.datos_cierre_turno_bot = None
                    self.main_window.finalizar_turno_bot(fd, cd, val_bot)
            else:
                self.main_window.status_bar.showMessage("?? Haz clic sobre una de las fichas del BOT resaltadas en rosa.")
            return

        """v2.5: Turno humano con Arquitectura Inmutable y Foto Pre-Movimiento."""
        if not self.main_window.game_active or self.main_window.turno_actual != "HUMANO":
            return

        if self.main_window.en_penalizacion_parpadeo:
            return

        box_size = 50
        col = int(event.position().x() // box_size)
        fila = int(event.position().y() // box_size)

        if not (0 <= fila < 8 and 0 <= col < 8):
            return

        # --- CASO A: EL JUGADOR YA EST芍 EN MEDIO DE UN COMBO ---
        if self.main_window.en_combo_captura:
            if (fila, col) in self.main_window.movimientos_validos:
                f_origen, c_origen = self.main_window.pieza_en_combo
                valor_pieza = self.main_window.MyBoard[f_origen][c_origen]

                df_u = 1 if fila > f_origen else -1
                dc_u = 1 if col > c_origen else -1

                # Limpieza f赤sica de la pieza comida
                f_s, c_s = f_origen + df_u, c_origen + dc_u
                while f_s != fila and c_s != col:
                    if self.main_window.MyBoard[f_s][c_s] in (1, 3):
                        self.main_window.MyBoard[f_s][c_s] = 0
                        break
                    f_s += df_u
                    c_s += dc_u

                self.main_window.MyBoard[fila][col] = valor_pieza
                self.main_window.MyBoard[f_origen][c_origen] = 0
                self.main_window.actualizar_contadores_interfaz()

                # Coronaci車n inmediata en medio de combo (Regla oficial: se detiene)
                if valor_pieza == 2 and fila == 0:
                    self.main_window.MyBoard[fila][col] = 4
                    self.main_window.status_bar.showMessage("?? ?Coronada! La Reina nace y el turno termina.")
                    self.main_window.interrumpir_timers_combo()
                    self.main_window.en_combo_captura = False
                    self.main_window.pieza_en_combo = None
                    self.main_window.pieza_seleccionada = None
                    self.main_window.movimientos_validos.clear()
                    self.update()
                    self.main_window.registrar_progreso_tablas(hubo_captura=True, valor_pieza_movida=valor_pieza)
                    self.main_window.cambiar_turno("BOT")
                    return

                # Buscar si el combo contin迆a
                saltos_sig = self.main_window.calcular_saltos_continuos(fila, col, (-df_u, -dc_u))

                if saltos_sig:
                    self.main_window.pieza_en_combo = (fila, col)
                    self.main_window.pieza_seleccionada = (fila, col)
                    self.main_window.movimientos_validos = saltos_sig
                    self.update()
                    self.main_window.iniciar_cuenta_regresiva_combo(fila, col, saltos_sig)
                else:
                    self.main_window.interrumpir_timers_combo()
                    self.main_window.en_combo_captura = False
                    self.main_window.pieza_en_combo = None
                    self.main_window.pieza_seleccionada = None
                    self.main_window.movimientos_validos.clear()
                    self.update()
                    self.main_window.registrar_progreso_tablas(hubo_captura=True, valor_pieza_movida=valor_pieza)
                    self.main_window.cambiar_turno("BOT")
            return
        # --- CASO B: TURNO NORMAL EST芍NDAR (PRIMER CLIC DEL MOVIMIENTO DEL JUGADOR) ---
        if self.main_window.MyBoard[fila][col] in (2, 4):
            # 1. Tomamos la Foto Anal赤tica del peso m芍ximo global ANTES de mover
            piezas_max, peso_max_original = self.main_window.obtener_piezas_con_maxima_captura_global("HUMANO")

            # 2. Si "Forzar Captura" est芍 activo, bloqueamos la selecci車n de piezas sub車ptimas
            if self.main_window.regla_forzar_captura:
                if piezas_max and (fila, col) not in piezas_max:
                    self.main_window.pieza_seleccionada = None
                    self.main_window.movimientos_validos.clear()
                    self.main_window.status_bar.showMessage(
                        f"?? ?M芍XIMA CAPTURA! Hay rutas de {peso_max_original} fichas. Elige la correcta.")
                    self.update()
                    return

            self.main_window.pieza_seleccionada = (fila, col)
            self.main_window.calcular_movimientos_validos_humano(fila, col)

            # 3. Filtrar movimientos de la ficha elegida si Forzar Captura est芍 activo
            if self.main_window.regla_forzar_captura:
                saltos_validos = []
                for f_v, c_v in self.main_window.movimientos_validos:
                    df_u, dc_u = (1 if f_v > fila else -1), (1 if c_v > col else -1)

                    # Simulaci車n local ultra-r芍pida (Usando la nueva funci車n Inmune v2.5)
                    # No necesitamos restaurar nada porque usamos un clon interno
                    tablero_clon = [f[:] for f in self.main_window.MyBoard]
                    tablero_clon[f_v][c_v] = tablero_clon[fila][col]
                    tablero_clon[fila][col] = 0
                    # La funci車n de peso ya se encarga de borrar la intermedia en su clon

                    peso_rama = 1 + self.main_window.calcular_peso_maximo_captura(f_v, c_v, tablero_clon,
                                                                                  vector_prohibido=(-df_u, -dc_u))

                    if peso_rama == peso_max_original:
                        saltos_validos.append((f_v, c_v))

                if saltos_validos:
                    self.main_window.movimientos_validos = saltos_validos

            self.main_window.status_bar.showMessage(f"Ficha seleccionada en ({fila}, {col})")
            self.update()


        elif self.main_window.pieza_seleccionada and (fila, col) in self.main_window.movimientos_validos:
            # Guardar instant芍nea para poder deshacer este turno completo (Humano + BOT)
            self.main_window.guardar_instantanea_undo()

            f_origen, c_origen = self.main_window.pieza_seleccionada
            valor_pieza = self.main_window.MyBoard[f_origen][c_origen]

            # FOTO PRE-MOVIMIENTO EXACTA (Antes de alterar la matriz f赤sica)
            piezas_max_pre, peso_max_arbitraje = self.main_window.obtener_piezas_con_maxima_captura_global("HUMANO")
            fue_salto_captura = False
            df_usado = 1 if fila > f_origen else -1
            dc_usado = 1 if col > c_origen else -1

            # Barrido diagonal real para eliminar la pieza enemiga de la matriz f赤sica
            f_scan, c_scan = f_origen + df_usado, c_origen + dc_usado
            while f_scan != fila and c_scan != col:
                if self.main_window.MyBoard[f_scan][c_scan] in (1, 3):
                    self.main_window.MyBoard[f_scan][c_scan] = 0
                    fue_salto_captura = True
                    break

                f_scan += df_usado
                c_scan += dc_usado

            # Trasladar la pieza a su destino y vaciar el origen
            self.main_window.MyBoard[fila][col] = valor_pieza
            self.main_window.MyBoard[f_origen][c_origen] = 0

            if fue_salto_captura:
                self.main_window.actualizar_contadores_interfaz()

                # 1. VERIFICAR COMBO CONTINUO: Escaneamos si nacen nuevos saltos
                saltos_siguientes = self.main_window.calcular_saltos_continuos(
                    fila, col, vector_prohibido=(-df_usado, -dc_usado)
                )

                if saltos_siguientes:
                    self.main_window.en_combo_captura = True
                    self.main_window.pieza_en_combo = (fila, col)
                    self.main_window.pieza_seleccionada = (fila, col)
                    self.main_window.movimientos_validos = saltos_siguientes
                    self.main_window.status_bar.showMessage("?Combo detectado! Contin迆a capturando.")
                    self.update()
                    self.main_window.iniciar_cuenta_regresiva_combo(fila, col, saltos_siguientes)
                    return
                else:
                    # --- LA CADENA DE SALTOS TERMIN車 DEFINITIVAMENTE ---
                    comidas_realizadas = 1
                    self.main_window.pieza_seleccionada = None
                    self.main_window.movimientos_validos.clear()
                    self.main_window.registrar_progreso_tablas(hubo_captura=True, valor_pieza_movida=valor_pieza)

                    if self.main_window.regla_soplado_automatico and comidas_realizadas < peso_max_arbitraje:
                        pausado = self.main_window.resolver_soplado_inteligente(
                            "HUMANO", piezas_max_pre, peso_max_arbitraje,
                            orig_movido=(f_origen, c_origen), dest_movido=(fila, col),
                            datos_coronacion=(fila, col, valor_pieza)
                        )
                        if pausado:
                            return

                    self.main_window.evaluar_coronacion(fila, col, valor_pieza)
                    self.update()
                    self.main_window.cambiar_turno("BOT")
                    return


            else:

                # --- CASO: MOVIMIENTO SIMPLE REGULAR ---
                self.main_window.status_bar.showMessage(f"Movimiento simple a ({fila}, {col})")
                self.main_window.pieza_seleccionada = None
                self.main_window.movimientos_validos.clear()
                self.main_window.registrar_progreso_tablas(hubo_captura=False, valor_pieza_movida=valor_pieza)

                if self.main_window.regla_soplado_automatico and peso_max_arbitraje > 0:
                    pausado = self.main_window.resolver_soplado_inteligente(
                        "HUMANO", piezas_max_pre, peso_max_arbitraje,
                        orig_movido=(f_origen, c_origen), dest_movido=(fila, col),
                        datos_coronacion=(fila, col, valor_pieza)
                    )

                    if pausado:
                        return

                self.main_window.evaluar_coronacion(fila, col, valor_pieza)
                self.update()
                self.main_window.cambiar_turno("BOT")

                return

        else:
            self.main_window.pieza_seleccionada = None
            self.main_window.movimientos_validos.clear()
            self.main_window.status_bar.showMessage("Selecci車n cancelada.")
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)

        for f in range(8):
            for c in range(8):
                # 1. Dibujar el fondo del cuadro
                x, y = c * 50, f * 50
                color_fondo = QColor("#D18B47") if (f + c) % 2 == 0 else QColor("#FFCE9E")
                painter.fillRect(x, y, 50, 50, color_fondo)

                # 2. Resaltar movimientos v芍lidos
                if (f, c) in self.main_window.movimientos_validos:
                    painter.setBrush(QColor(0, 255, 0, 120))
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.drawRect(x, y, 50, 50)

                # 2.5 Resaltar fichas infractoras del BOT cuando el Humano elige cu芍l soplar
                if self.main_window.esperando_eleccion_soplado and (f, c) in self.main_window.candidatos_soplado_bot:
                    painter.setBrush(QColor(255, 0, 128, 160))
                    painter.setPen(QPen(QColor("#FF0080"), 3))
                    painter.drawRect(x + 2, y + 2, 46, 46)

                # 2.8 Resaltar en MORADO PARPADEANTE la ficha que ser芍 eliminada por Soplado (3 seg)
                if self.main_window.en_penalizacion_parpadeo and (f, c) in self.main_window.piezas_a_parpadear:
                    if self.main_window.color_parpadeo_activo:
                        painter.setBrush(QColor(176, 38, 255, 190))  # Morado ne車n transl迆cido
                        painter.setPen(QPen(QColor("#E066FF"), 3))
                        painter.drawRect(x + 2, y + 2, 46, 46)

                # 3. Extraer pieza de la matriz sagrada
                try:
                    pieza = self.main_window.MyBoard[f][c]
                except IndexError:
                    continue

                if pieza != 0:
                    # Sombra de la pieza
                    painter.setBrush(QColor(0, 0, 0, 80))
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.drawEllipse(x + 7, y + 7, 36, 36)

                    # Color de la pieza seg迆n bando (o morado intenso si est芍 parpadeando)
                    if (self.main_window.en_penalizacion_parpadeo
                            and (f, c) in self.main_window.piezas_a_parpadear
                            and self.main_window.color_parpadeo_activo):
                        painter.setBrush(QColor("#9D00FF"))
                    elif pieza in (1, 3):  # ROJAS (BOT)
                        painter.setBrush(QColor("#CC0000"))
                    elif pieza in (2, 4):  # BLANCAS (HUMANO)
                        painter.setBrush(QColor("#F0F0F0"))

                    painter.setPen(QPen(Qt.GlobalColor.black, 2))
                    painter.drawEllipse(x + 5, y + 5, 36, 36)

                    # 4. Dibujar distintivo de REINA
                    if pieza in (3, 4):
                        painter.setPen(QPen(QColor("#FFD700"), 3))
                        painter.drawEllipse(x + 12, y + 12, 22, 22)

                        painter.setPen(QColor("#FFD700"))
                        font = QFont('Arial', 10, QFont.Weight.Bold)
                        painter.setFont(font)
                        painter.drawText(x + 18, y + 30, "K")

        # 5. Resaltar pieza seleccionada (Borde verde)
        if self.main_window.pieza_seleccionada:
            fs, cs = self.main_window.pieza_seleccionada
            painter.setPen(QPen(QColor("#00FF00"), 3))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(cs * 50 + 2, fs * 50 + 2, 46, 46)

# =====================================================================
# SEGUNDA PARTE: MOTOR DE JUEGO, CONTADORES E IA DEL BOT
# =====================================================================

class DamasGame(QMainWindow):
    def __init__(self):
        super().__init__()

        # NUEVA: Control de dificultad del BOT (1: Principiante, 2: Intermedio, 3: Maestro)
        self.nivel_dificultad_bot = 2

        # NUEVAS: Reglas booleanas configurables de captura y soplado
        self.regla_forzar_captura = False  # Por defecto False (Libertad estrat谷gica)
        self.regla_soplado_automatico = True  # Por defecto True (Castigo implacable de "bobas")

        # NUEVAS: Reglas configurables para el BOT
        self.regla_bot_forzar = False  # Default: False (Permite al BOT regalar piezas por estrategia)
        self.regla_bot_soplado = True  # Default: True (El BOT tambi谷n sufre soplados si omite comer)

        self.MyBoard = [[0 for _ in range(8)] for _ in range(8)]
        self.game_active = True

        self.pieza_seleccionada = None
        self.movimientos_validos = []
        self.turno_actual = "HUMANO"

        # NUEVAS: Variables para el control de combos encadenados
        self.en_combo_captura = False
        self.pieza_en_combo = None      # Guardar芍 la tupla (fila, col) de la ficha bloqueada
        self.ultimo_vector_salto = None # Guardar芍 (df, dc) para calcular el no-retorno

        # NUEVAS: Variables para el control de la penalizaci車n por tiempo
        self.timer_oportunidad = None  # QTimer de 3 segundos
        self.timer_parpadeo = None     # QTimer para la animaci車n de 2 segundos
        self.timer_ciclo_color = None  # QTimer r芍pido (200ms) para alternar el color
        self.en_penalizacion_parpadeo = False
        self.color_parpadeo_activo = True
        self.piezas_a_parpadear = []   # Lista de tuplas [(f1, c1), (f2, c2)]

        # --- CONTROL DE EMPATES (TABLAS) Y SEM芍FORO DE TURNO ---
        self.bot_esta_moviendo = False
        self.contador_movimientos_tablas = 0  # L赤mite: 30 turnos sin captura ni avance de pe車n
        self.historial_posiciones = {}        # Registro para Triple Repetici車n

        # --- SOPLADO SELECTIVO POR EMPATE DE INFRACTORES ---
        self.esperando_eleccion_soplado = False
        self.candidatos_soplado_bot = []
        self.datos_cierre_turno_bot = None  # Guarda (fd, cd, val_bot) mientras el humano elige
        self.cola_pasos_combo_bot = []  # Guarda los pasos pendientes de un combo calculado por Minimax
        # --- CEREBRO DE APRENDIZAJE PERSISTENTE ---
        self.archivo_memoria = "cerebro_bot.json"
        self.memoria_aprendida = self.cargar_memoria_bot()
        self.estados_partida_actual = []  # Registra las posiciones jugadas en la partida en curso
        # --- PILA DE RETROCESO (UNDO / DEPURACI車N) ---
        self.pila_deshacer = []

        self.init_board_setup()
        self.init_ui()

    def init_board_setup(self):
        # Fichas Rojas (IA): Primeras 3 filas
        for fila in range(3):
            for col in range(8):
                if (fila + col) % 2 != 0:
                    self.MyBoard[fila][col] = 1

        # Fichas Blancas (Humano): 迆ltimas 3 filas
        for fila in range(5, 8):
            for col in range(8):
                if (fila + col) % 2 != 0:
                    self.MyBoard[fila][col] = 2
        """TestScenario
        # Vaciar el tablero por completo primero
        self.MyBoard = [[0 for _ in range(8)] for _ in range(8)]

        # --- ESCENARIO DE PRUEBA DE M芍XIMA CAPTURA ---

        # 1. FICHA A (Humano, Fila inferior): Tiene un COMBO M芍XIMO DE 2 CAPTURAS
        self.MyBoard[6][1] = 2  # Tu Pe車n Blanco (Ficha A)
        self.MyBoard[5][2] = 1  # Pe車n Rojo del BOT (Primera comida)
        self.MyBoard[3][4] = 1  # Pe車n Rojo del BOT (Segunda comida en cadena)

        # 2. FICHA B (Humano, Fila superior): Tiene una CAPTURA SIMPLE DE 1 FICHA
        self.MyBoard[4][7] = 2  # Tu Pe車n Blanco (Ficha B)
        self.MyBoard[3][6] = 1  # Pe車n Rojo del BOT (Comida simple aislada)"""

    def init_ui(self):
        self.setWindowTitle('Damas Game - IA Laboratory Engine v3.1')
        self.setFixedSize(580, 460)
        self.setStyleSheet("background-color: #1a1a1a; color: white;")

        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)
        self.tablero = TableroDamas(self)

        # --- BARRA DE MEN迆 SUPERIOR ---
        self.menu_bar = QMenuBar(self)
        self.setMenuBar(self.menu_bar)
        self.menu_bar.setStyleSheet("""
            QMenuBar { background-color: #222; color: white; border-bottom: 1px solid #333; }
            QMenuBar::item:selected { background-color: #444; }
            QMenu { background-color: #222; color: white; border: 1px solid #333; }
            QMenu::item:selected { background-color: #00FF00; color: black; }
        """)

        menu_juego = self.menu_bar.addMenu("&Juego")
        accion_reiniciar = menu_juego.addAction("&Reiniciar Partida")
        accion_reiniciar.triggered.connect(self.reiniciar_partida)

        accion_salir = menu_juego.addAction("&Salir")
        accion_salir.triggered.connect(QApplication.instance().quit)

        # --- PANEL DE CONTROL LATERAL DERECHO ---
        self.panel_control = QWidget(self.central_widget)
        self.panel_control.setGeometry(405, 0, 175, 440)
        self.panel_control.setStyleSheet("background-color: #111; border-left: 2px solid #333;")

        font_titulos = QFont('MS Sans Serif', 10, QFont.Weight.Bold)
        font_valores = QFont('MS Sans Serif', 14, QFont.Weight.Bold)

        # Etiquetas de Bajas del Humano (Fichas rojas eliminadas)
        self.label_titulo_humano = QLabel('Comidas por ti:', self.panel_control)
        self.label_titulo_humano.setGeometry(10, 15, 155, 20)
        self.label_titulo_humano.setFont(font_titulos)
        self.label_titulo_humano.setStyleSheet("color: #55FF55; border: none;")

        self.label_bajas_humano = QLabel('0 / 12', self.panel_control)
        self.label_bajas_humano.setGeometry(10, 38, 155, 25)
        self.label_bajas_humano.setFont(font_valores)
        self.label_bajas_humano.setStyleSheet("color: #00FF00; border: none;")

        # Etiquetas de Bajas del BOT (Fichas blancas eliminadas)
        self.label_titulo_bot = QLabel('Comidas por BOT:', self.panel_control)
        self.label_titulo_bot.setGeometry(10, 80, 155, 20)
        self.label_titulo_bot.setFont(font_titulos)
        self.label_titulo_bot.setStyleSheet("color: #FF5555; border: none;")

        self.label_bajas_bot = QLabel('0 / 12', self.panel_control)
        self.label_bajas_bot.setGeometry(10, 103, 155, 25)
        self.label_bajas_bot.setFont(font_valores)
        self.label_bajas_bot.setStyleSheet("color: #FF3333; border: none;")

        # --- CHECKBOXES DE CONFIGURACI車N DE REGLAS COMPETITIVAS ---
        font_subtitulos = QFont('MS Sans Serif', 8, QFont.Weight.Bold)
        stylesheet_chk = """
            QCheckBox { color: #BBB; border: none; }
            QCheckBox::indicator { width: 12px; height: 12px; border: 2px solid #555; border-radius: 3px; background: #222; }
            QCheckBox::indicator:checked { background: #00FF00; border-color: #00FF00; }
            QCheckBox:hover { color: white; }
        """

        # --- SECCI車N HUMANO ---
        lbl_humano_rules = QLabel('REGLAS JUGADOR:', self.panel_control)
        lbl_humano_rules.setGeometry(12, 145, 150, 15)
        lbl_humano_rules.setFont(font_subtitulos)
        lbl_humano_rules.setStyleSheet("color: #55FF55; border: none;")

        self.chk_forzar = QCheckBox("Forzar Captura", self.panel_control)
        self.chk_forzar.setGeometry(12, 165, 150, 18)
        self.chk_forzar.setFont(font_subtitulos)
        self.chk_forzar.setStyleSheet(stylesheet_chk)
        self.chk_forzar.setChecked(self.regla_forzar_captura)
        self.chk_forzar.toggled.connect(self.actualizar_reglasbox)

        self.chk_soplado = QCheckBox("Soplado / Boba", self.panel_control)
        self.chk_soplado.setGeometry(12, 185, 150, 18)
        self.chk_soplado.setFont(font_subtitulos)
        self.chk_soplado.setStyleSheet(stylesheet_chk)
        self.chk_soplado.setChecked(self.regla_soplado_automatico)
        self.chk_soplado.toggled.connect(self.actualizar_reglasbox)

        # --- SECCI車N BOT ---
        lbl_bot_rules = QLabel('REGLAS BOT (IA):', self.panel_control)
        lbl_bot_rules.setGeometry(12, 215, 150, 15)
        lbl_bot_rules.setFont(font_subtitulos)
        lbl_bot_rules.setStyleSheet("color: #FF5555; border: none;")

        self.chk_bot_forzar = QCheckBox("Forzar Captura", self.panel_control)
        self.chk_bot_forzar.setGeometry(12, 235, 150, 18)
        self.chk_bot_forzar.setFont(font_subtitulos)
        self.chk_bot_forzar.setStyleSheet(stylesheet_chk)
        self.chk_bot_forzar.setChecked(self.regla_bot_forzar)
        self.chk_bot_forzar.toggled.connect(self.actualizar_reglasbox)

        self.chk_bot_soplado = QCheckBox("Soplado / Boba", self.panel_control)
        self.chk_bot_soplado.setGeometry(12, 255, 150, 18)
        self.chk_bot_soplado.setFont(font_subtitulos)
        self.chk_bot_soplado.setStyleSheet(stylesheet_chk)
        self.chk_bot_soplado.setChecked(self.regla_bot_soplado)
        self.chk_bot_soplado.toggled.connect(self.actualizar_reglasbox)

        # --- SECCI車N DE DIFICULTAD DE LA IA ---
        lbl_ia_level = QLabel('DIFICULTAD BOT:', self.panel_control)
        lbl_ia_level.setGeometry(12, 285, 150, 15)
        lbl_ia_level.setFont(font_subtitulos)
        lbl_ia_level.setStyleSheet("color: #FFA500; border: none;")

        self.btn_nv1 = QPushButton('L1', self.panel_control)
        self.btn_nv1.setGeometry(12, 305, 45, 25)
        self.btn_nv1.setCheckable(True)
        self.btn_nv1.clicked.connect(lambda: self.cambiar_dificultad_bot(1))

        self.btn_nv2 = QPushButton('L2', self.panel_control)
        self.btn_nv2.setGeometry(62, 305, 45, 25)
        self.btn_nv2.setCheckable(True)
        self.btn_nv2.clicked.connect(lambda: self.cambiar_dificultad_bot(2))

        self.btn_nv3 = QPushButton('L3', self.panel_control)
        self.btn_nv3.setGeometry(112, 305, 45, 25)
        self.btn_nv3.setCheckable(True)
        self.btn_nv3.clicked.connect(lambda: self.cambiar_dificultad_bot(3))

        style_nv = """
            QPushButton { background-color: #222; color: #888; border: 1px solid #444; font-weight: bold; border-radius: 3px; }
            QPushButton:checked { background-color: #FFA500; color: black; border-color: white; }
            QPushButton:hover { color: white; }
        """
        self.btn_nv1.setStyleSheet(style_nv)
        self.btn_nv2.setStyleSheet(style_nv)
        self.btn_nv3.setStyleSheet(style_nv)
        self.btn_nv2.setChecked(True)

        # --- BOT車N DESHACER JUGADA (DEPURACI車N) ---
        self.btn_deshacer = QPushButton('? DESHACER', self.panel_control)
        self.btn_deshacer.setGeometry(12, 345, 150, 30)
        self.btn_deshacer.setFont(font_subtitulos)
        self.btn_deshacer.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_deshacer.setStyleSheet("""
            QPushButton { background-color: #222; color: #00BFFF; border: 1px solid #00BFFF; border-radius: 4px; }
            QPushButton:hover { background-color: #00BFFF; color: #000; }
            QPushButton:disabled { color: #555; border-color: #333; }
        """)
        self.btn_deshacer.clicked.connect(self.deshacer_ultima_jugada)

        # --- BOT車N DE REINICIAR ---
        self.btn_reiniciar = QPushButton('REINICIAR', self.panel_control)
        self.btn_reiniciar.setGeometry(12, 385, 150, 35)
        self.btn_reiniciar.setFont(font_titulos)
        self.btn_reiniciar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_reiniciar.setStyleSheet("""
            QPushButton { background-color: #222; color: #00FF00; border: 2px solid #00FF00; border-radius: 5px; }
            QPushButton:hover { background-color: #00FF00; color: #000; }
            QPushButton:pressed { background-color: #009900; }
        """)
        self.btn_reiniciar.clicked.connect(self.reiniciar_partida)

        # --- BARRA DE ESTADO ---
        self.status_bar = QStatusBar(self)
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Tu turno (Fichas Blancas). Elige una pieza.")

    def cambiar_turno(self, nuevo_turno):
        if not self.game_active:
            return

        # Verificar si la partida termin車 por victoria, bloqueo o tablas antes de continuar
        if self.verificar_condiciones_fin_partida(nuevo_turno):
            self.chk_forzar.setEnabled(False)
            self.chk_soplado.setEnabled(False)
            self.chk_bot_forzar.setEnabled(False)
            self.chk_bot_soplado.setEnabled(False)
            return

        self.turno_actual = nuevo_turno
        if nuevo_turno == "BOT":
            self.status_bar.showMessage("El BOT Rojo est芍 pensando...")
            self.chk_forzar.setEnabled(False)
            self.chk_soplado.setEnabled(False)
            self.chk_bot_forzar.setEnabled(False)
            self.chk_bot_soplado.setEnabled(False)

            self.analizar_y_calibrar_cerebro_bot()

            if not self.bot_esta_moviendo:
                self.bot_esta_moviendo = True
                QTimer.singleShot(600, self.ejecutar_turno_bot)
        else:
            self.bot_esta_moviendo = False
            self.status_bar.showMessage(f"Tu turno (Blancas). | Reloj Tablas: {self.contador_movimientos_tablas}/30")
            self.chk_forzar.setEnabled(True)
            self.chk_soplado.setEnabled(True)
            self.chk_bot_forzar.setEnabled(False)
            self.chk_bot_soplado.setEnabled(False)

    def registrar_progreso_tablas(self, hubo_captura, valor_pieza_movida):
        """
        Reinicia el reloj de tablas si hubo captura o movi車 un pe車n (1 o 2).
        Si solo se movi車 una Reina (3 o 4) sin comer, incrementa el contador.
        """
        if hubo_captura or valor_pieza_movida in (1, 2):
            self.contador_movimientos_tablas = 0
            self.historial_posiciones.clear()  # Una captura o avance cambia irreversiblemente el juego
        else:
            self.contador_movimientos_tablas += 1

    def verificar_condiciones_fin_partida(self, turno_a_evaluar):
        """
        芍rbitro de Cierre v3.1: Eval迆a Victoria, Derrota por Bloqueo, Leyes de Tablas
        y guarda el aprendizaje en cerebro_bot.json al finalizar.
        Devuelve True si la partida termin車, False si contin迆a.
        """
        # 1. Conteo de piezas vivas
        vivas_bot = sum(1 for f in range(8) for c in range(8) if self.MyBoard[f][c] in (1, 3))
        vivas_humano = sum(1 for f in range(8) for c in range(8) if self.MyBoard[f][c] in (2, 4))

        if vivas_bot == 0:
            self.game_active = False
            self.guardar_memoria_bot(-1.0)
            self.status_bar.showMessage("?? ?VICTORIA! Has eliminado todas las piezas del BOT.")
            return True
        if vivas_humano == 0:
            self.game_active = False
            self.guardar_memoria_bot(1.0)
            self.status_bar.showMessage("?? DERROTA. El BOT ha eliminado todas tus piezas.")
            return True

        # 2. Ley de Tablas por 30 movimientos de Reinas sin captura ni avance de pe車n
        if self.contador_movimientos_tablas >= 30:
            self.game_active = False
            self.guardar_memoria_bot(0.0)
            self.status_bar.showMessage("?? TABLAS (Empate): 30 movimientos sin capturas ni avance de pe車n.")
            return True

        # 3. Ley de Tablas por Triple Repetici車n de Posici車n
        huella_tablero = (turno_a_evaluar, tuple(tuple(fila) for fila in self.MyBoard))
        repeticiones = self.historial_posiciones.get(huella_tablero, 0) + 1
        self.historial_posiciones[huella_tablero] = repeticiones

        if repeticiones >= 3:
            self.game_active = False
            self.guardar_memoria_bot(0.0)
            self.status_bar.showMessage("?? TABLAS (Empate): Posici車n repetida 3 veces.")
            return True

        # 4. Verificaci車n de Bloqueo (Sin movimientos legales)
        movs_actual = self.obtener_todos_los_movimientos(self.MyBoard, turno_a_evaluar)
        if not movs_actual:
            otro_bando = "BOT" if turno_a_evaluar == "HUMANO" else "HUMANO"
            movs_otro = self.obtener_todos_los_movimientos(self.MyBoard, otro_bando)

            self.game_active = False
            if not movs_otro:
                self.guardar_memoria_bot(0.0)
                self.status_bar.showMessage("?? TABLAS (Empate): Bloqueo mutuo, ning迆n jugador puede mover.")
            elif turno_a_evaluar == "HUMANO":
                self.guardar_memoria_bot(1.0)
                self.status_bar.showMessage("?? DERROTA POR BLOQUEO: No tienes movimientos legales disponibles.")
            else:
                self.guardar_memoria_bot(-1.0)
                self.status_bar.showMessage("?? ?VICTORIA POR BLOQUEO! El BOT no tiene movimientos.")
            return True

        return False

    def evaluar_coronacion(self, fila, col, bando):
        if bando == 2 and fila == 0:
            self.MyBoard[fila][col] = 4
            self.status_bar.showMessage(f"?? ?Tu pieza se ha coronado como REINA en ({fila}, {col})!")
        elif bando == 1 and fila == 7:
            self.MyBoard[fila][col] = 3
            self.status_bar.showMessage(f"?? El BOT ha coronado una REINA en ({fila}, {col})")

    def obtener_capturas_recursivas_reina(self, fila, col, visitados_piezas=None, vector_anterior=None):
        """
        NUEVO: Escanea de forma recursiva todos los saltos de combo para la Reina Voladora
        impidiendo estrictamente regresar por el vector opuesto.
        """
        if visitados_piezas is None:
            visitados_piezas = set()

        saltos_validos = []
        # Las 4 direcciones diagonales del espacio bidimensional
        direcciones = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for df, dc in direcciones:
            # REGLA DE NO-RETORNO: Bloquear el vector inverso exacto del salto anterior
            if vector_anterior and (df == -vector_anterior[0] and dc == -vector_anterior[1]):
                continue

            pieza_enemiga_detectada = None
            f_actual, c_actual = fila + df, col + dc

            # Lanzar el rayo vectorial de la Reina Voladora
            while 0 <= f_actual < 8 and 0 <= c_actual < 8:
                val_celda = self.MyBoard[f_actual][c_actual]

                if val_celda == 0:
                    if pieza_enemiga_detectada:
                        # Hemos encontrado una casilla de aterrizaje v芍lida tras saltar al enemigo
                        f_enemiga, c_enemiga = pieza_enemiga_detectada
                        if (f_enemiga, c_enemiga) not in visitados_piezas:
                            # Guardamos este salto v芍lido
                            saltos_validos.append({
                                "destino": (f_actual, c_actual),
                                "comida": (f_enemiga, c_enemiga),
                                "vector": (df, dc)
                            })
                    # Si no hay enemigo a迆n, la reina sigue desliz芍ndose por las celdas vac赤as
                elif val_celda in (1, 3): # Enemigo detectado (Rojo normal o Reina)
                    if pieza_enemiga_detectada:
                        break # Bloqueo: No se pueden saltar dos piezas enemigas juntas
                    pieza_enemiga_detectada = (f_actual, c_actual)
                else:
                    break # Bloqueo: Choc車 con una pieza aliada propia

                f_actual += df
                c_actual += dc

        return saltos_validos

    def actualizar_contadores_interfaz(self):
        """Escanea la matriz para calcular las bajas de forma exacta en tiempo real."""
        vivas_rojas = 0
        vivas_blancas = 0

        for fila in range(8):
            for col in range(8):
                val = self.MyBoard[fila][col]
                if val in (1, 3):
                    vivas_rojas += 1
                elif val in (2, 4):
                    vivas_blancas += 1

        comidas_por_humano = 12 - vivas_rojas
        comidas_por_bot = 12 - vivas_blancas

        self.label_bajas_humano.setText(f"{comidas_por_humano} / 12")
        self.label_bajas_bot.setText(f"{comidas_por_bot} / 12")

    def calcular_movimientos_validos_humano(self, fila, col):
        """Calcula movimientos simples y saltos para peones (2) y Reinas Voladoras (4) en su primer movimiento."""
        self.movimientos_validos.clear()
        tipo_pieza = self.MyBoard[fila][col]

        # 1. LOGICA DE PE車N NORMAL (Mantiene su comportamiento estable de corto alcance)
        if tipo_pieza == 2:
            f_simple = fila - 1
            if f_simple >= 0:
                for c_simple in [col - 1, col + 1]:
                    if 0 <= c_simple < 8 and self.MyBoard[f_simple][c_simple] == 0:
                        self.movimientos_validos.append((f_simple, c_simple))

            f_salto = fila - 2
            f_intermedia = fila - 1
            if f_salto >= 0:
                for c_dir in [-1, 1]:
                    c_intermedia = col + c_dir
                    c_salto = col + (c_dir * 2)
                    if 0 <= c_salto < 8:
                        vecino = self.MyBoard[f_intermedia][c_intermedia]
                        if vecino in (1, 3) and self.MyBoard[f_salto][c_salto] == 0:
                            self.movimientos_validos.append((f_salto, c_salto))

        # 2. LOGICA DE REINA VOLADORA (Rayo continuo corregido para el inicio del turno)
        elif tipo_pieza == 4:
            direcciones = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

            for df, dc in direcciones:
                f_actual = fila + df
                c_actual = col + dc
                pieza_enemiga_detectada = None

                while 0 <= f_actual < 8 and 0 <= c_actual < 8:
                    val_celda = self.MyBoard[f_actual][c_actual]

                    if not pieza_enemiga_detectada:
                        if val_celda == 0:
                            # Permitir el movimiento de acecho o desplazamiento libre por la diagonal
                            self.movimientos_validos.append((f_actual, c_actual))
                        elif val_celda in (1, 3):
                            pieza_enemiga_detectada = (f_actual, c_actual)
                        else:
                            break  # Bloqueado por ficha aliada
                    else:
                        if val_celda == 0:
                            # Registrar la casilla de aterrizaje como una opci車n de captura disponible
                            self.movimientos_validos.append((f_actual, c_actual))
                        else:
                            break  # Bloqueado por otra pieza detr芍s del enemigo

                    f_actual += df
                    c_actual += dc

    def calcular_peso_maximo_captura(self, fila, col, tablero_actual=None, visitados=None, vector_prohibido=None):
        """v2.5: Versi車n de Inmutabilidad Absoluta. No usa Backtracking."""
        if visitados is None: visitados = set()

        # Si es la primera llamada, usamos el tablero real, de lo contrario usamos el simulado
        if tablero_actual is None:
            tablero_actual = [fila[:] for fila in self.MyBoard]

        # Buscamos saltos sobre el tablero que estamos procesando
        saltos = self.obtener_saltos_desde_tablero(fila, col, tablero_actual, vector_prohibido)

        if not saltos:
            return 0

        max_comidas = 0
        tipo_pieza = tablero_actual[fila][col]

        for f_dest, c_dest in saltos:
            df = 1 if f_dest > fila else -1
            dc = 1 if c_dest > col else -1
            f_int, c_int = fila + df, col + dc

            # Localizar pieza intermedia
            if tipo_pieza in (3, 4):
                while 0 <= f_int < 8 and 0 <= c_int < 8 and tablero_actual[f_int][c_int] == 0:
                    f_int += df;
                    c_int += dc

            if (f_int, c_int) in visitados: continue

            # --- CREACI車N DE UN NUEVO UNIVERSO (No toca el anterior) ---
            nuevo_tablero = [f[:] for f in tablero_actual]
            nuevo_tablero[f_dest][c_dest] = tipo_pieza
            nuevo_tablero[fila][col] = 0
            nuevo_tablero[f_int][c_int] = 0

            nuevos_visitados = visitados.copy()
            nuevos_visitados.add((f_int, c_int))

            # Explorar el futuro en el nuevo tablero
            comidas_futuras = self.calcular_peso_maximo_captura(f_dest, c_dest, nuevo_tablero, nuevos_visitados,
                                                                (-df, -dc))
            total = 1 + comidas_futuras

            if total > max_comidas:
                max_comidas = total

        return max_comidas

    def obtener_saltos_desde_tablero(self, fila, col, tablero, vector_prohibido):
        """Ayudante que busca saltos en cualquier tablero (real o virtual)."""
        pieza = tablero[fila][col]
        enemigos = (1, 3) if pieza in (2, 4) else (2, 4)
        saltos = []

        if pieza == 2:
            dirs = [(-1, -1), (-1, 1)]
        elif pieza == 1:
            dirs = [(1, -1), (1, 1)]
        else:
            dirs = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for df, dc in dirs:
            if vector_prohibido and (df, dc) == vector_prohibido: continue

            nf, nc = fila + df, col + dc
            if pieza in (3, 4):  # Reina
                enemigo_visto = False
                while 0 <= nf < 8 and 0 <= nc < 8:
                    val = tablero[nf][nc]
                    if not enemigo_visto:
                        if val in enemigos:
                            enemigo_visto = (nf, nc)
                        elif val != 0:
                            break
                    else:
                        if val == 0:
                            saltos.append((nf, nc))
                        else:
                            break
                    nf += df;
                    nc += dc
            else:  # Pe車n
                sf, sc = fila + df * 2, col + dc * 2
                if 0 <= sf < 8 and 0 <= sc < 8:
                    if tablero[nf][nc] in enemigos and tablero[sf][sc] == 0:
                        saltos.append((sf, sc))
        return saltos

    def obtener_piezas_con_maxima_captura_global(self, bando):
        """
        UNIVERSAL v1.7: Devuelve una lista de tuplas [(fila, col)] con las piezas que cumplen
        estrictamente con la Ley de M芍xima Captura para el bando ('HUMANO' o 'BOT').
        """
        valores_bando = (2, 4) if bando == "HUMANO" else (1, 3)
        registro_piezas = {}
        max_bajas_globales = 0

        for f in range(8):
            for c in range(8):
                if self.MyBoard[f][c] in valores_bando:
                    peso = self.calcular_peso_maximo_captura(f, c)
                    if peso > 0:
                        if peso not in registro_piezas:
                            registro_piezas[peso] = []
                        registro_piezas[peso].append((f, c))
                        if peso > max_bajas_globales:
                            max_bajas_globales = peso

        if max_bajas_globales == 0:
            return [], 0
        return registro_piezas[max_bajas_globales], max_bajas_globales

    def ejecutar_turno_bot(self):
        """v3.1: Ejecuta combos completos planificados por Minimax con animaci車n paso a paso."""
        if not self.game_active or self.turno_actual != "BOT":
            self.bot_esta_moviendo = False
            self.cola_pasos_combo_bot.clear()
            return

        # --- MODO CONTINUACI車N DE COMBO EN CURSO ---
        if self.cola_pasos_combo_bot:
            paso_actual = self.cola_pasos_combo_bot.pop(0)
            (fo, co), (fd, cd), (fi, ci), peso_max_inicial, comidas_acumuladas, orig_inicial = paso_actual
            val_bot = self.MyBoard[fo][co]

            self.MyBoard[fo][co] = 0
            if 0 <= fi < 8 and 0 <= ci < 8 and self.MyBoard[fi][ci] in (2, 4):
                self.MyBoard[fi][ci] = 0
            self.MyBoard[fd][cd] = val_bot
            self.actualizar_contadores_interfaz()

            if self.cola_pasos_combo_bot:
                self.status_bar.showMessage(f"?? BOT ejecutando combo ({comidas_acumuladas} comidas)...")
                self.tablero.update()
                QTimer.singleShot(600, self.ejecutar_turno_bot)
                return
            else:
                # Fin de la cadena planificada
                self.registrar_progreso_tablas(hubo_captura=True, valor_pieza_movida=val_bot)
                if self.regla_bot_soplado and peso_max_inicial > comidas_acumuladas:
                    piezas_inf, _ = self.obtener_piezas_con_maxima_captura_global("BOT")
                    self.datos_cierre_turno_bot = (fd, cd, val_bot)
                    pausado = self.resolver_soplado_inteligente(
                        "BOT", piezas_inf, peso_max_inicial, orig_movido=orig_inicial, dest_movido=(fd, cd)
                    )
                    if pausado:
                        return
                    self.datos_cierre_turno_bot = None

                self.finalizar_turno_bot(fd, cd, val_bot)
                return

        # --- INICIO DE TURNO NORMAL DEL BOT ---
        piezas_max_bot, peso_max_bot = self.obtener_piezas_con_maxima_captura_global("BOT")
        tablero_fantasma = self.obtener_clon_sagrado()

        opciones_m = self.obtener_todos_los_movimientos(tablero_fantasma, "BOT")
        if not opciones_m:
            self.bot_esta_moviendo = False
            self.verificar_condiciones_fin_partida("BOT")
            return

        decision = None  # ((orig), (dest_final), tipo, ruta_capturas)

        if self.nivel_dificultad_bot == 3:
            mejor_v = float('-inf')
            opciones_m.sort(key=lambda m: -len(m[3]) if m[2] == "CAPTURA" else 1)

            piezas_totales = sum(1 for f in range(8) for c in range(8) if tablero_fantasma[f][c] != 0)
            profundidad_busqueda = 4 if piezas_totales <= 10 else 3

            for m in opciones_m:
                clon_m = copy.deepcopy(tablero_fantasma)
                self.ejecutar_movimiento_virtual(clon_m, m, "BOT")
                res = self.minimax(clon_m, profundidad_busqueda, float('-inf'), float('inf'), False)

                huella_sim = ("HUMANO", tuple(tuple(fila) for fila in clon_m))
                if huella_sim in self.historial_posiciones and res > 0:
                    res -= 3.5

                if res > mejor_v:
                    mejor_v = res
                    decision = m

        if not decision:
            capturas_m = [m for m in opciones_m if m[2] == "CAPTURA"]
            if capturas_m:
                # En Nivel 1/2 elige una cadena de captura disponible
                decision = random.choice(capturas_m)
            else:
                decision = random.choice(opciones_m)

        # --- EJECUCI車N DE LA DECISI車N ---
        (fo, co), (fd_final, cd_final), tipo, ruta_capturas = decision
        val_bot = self.MyBoard[fo][co]

        if tipo == "CAPTURA" and ruta_capturas:
            # Preparar cola de saltos para animar paso a paso
            pos_previa = (fo, co)
            for idx, (parada, comida) in enumerate(ruta_capturas, start=1):
                self.cola_pasos_combo_bot.append(
                    (pos_previa, parada, comida, peso_max_bot, idx, (fo, co))
                )
                pos_previa = parada

            # Ejecutar inmediatamente el primer salto de la cola
            self.ejecutar_turno_bot()
            return
        else:
            # Movimiento simple
            self.MyBoard[fo][co] = 0
            self.MyBoard[fd_final][cd_final] = val_bot
            self.registrar_progreso_tablas(hubo_captura=False, valor_pieza_movida=val_bot)

            if self.regla_bot_soplado and peso_max_bot > 0:
                self.datos_cierre_turno_bot = (fd_final, cd_final, val_bot)
                pausado = self.resolver_soplado_inteligente(
                    "BOT", piezas_max_bot, peso_max_bot, orig_movido=(fo, co), dest_movido=(fd_final, cd_final)
                )
                if pausado:
                    return
                self.datos_cierre_turno_bot = None

            self.finalizar_turno_bot(fd_final, cd_final, val_bot)

    def finalizar_turno_bot(self, f=None, c=None, valor=None):
        """Ejecuta coronaci車n, libera el sem芍foro del BOT, refresca tablero y cambia turno al humano."""
        if f is not None and c is not None:
            self.evaluar_coronacion(f, c, valor)
        self.bot_esta_moviendo = False
        self.tablero.update()
        self.cambiar_turno("HUMANO")

    def clonar_tablero(self, tablero_orig):
        """Crea una copia f赤sica absoluta para que la IA no toque el tablero real."""
        return [fila[:] for fila in tablero_orig]


    def verificar_si_bot_tenia_capturas_globales(self):
        """Escanea si el BOT ten赤a alguna captura obligatoria disponible en el tablero."""
        for f in range(8):
            for c in range(8):
                if self.MyBoard[f][c] in (1, 3):
                    if self.calcular_saltos_continuos(f, c):
                        return True
        return False


    def obtener_movimientos_simples_bot(self, f, c, lista_resultados):
        """Calcula pasos de aproximaci車n para peones y reinas del BOT."""
        pieza = self.MyBoard[f][c]
        # Pe車n rojo (1) solo baja, Reina (3) todas direcciones
        direcciones = [(1, -1), (1, 1)] if pieza == 1 else [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for df, dc in direcciones:
            nf, nc = f + df, c + dc
            if pieza == 3:  # Rayo de Reina
                while 0 <= nf < 8 and 0 <= nc < 8 and self.MyBoard[nf][nc] == 0:
                    lista_resultados.append(((f, c), (nf, nc)))
                    nf += df
                    nc += dc
            else:  # Paso de Pe車n
                if 0 <= nf < 8 and 0 <= nc < 8 and self.MyBoard[nf][nc] == 0:
                    lista_resultados.append(((f, c), (nf, nc)))

    def calcular_saltos_continuos(self, fila, col, vector_prohibido=None):
        """
        UNIVERSAL: Escanea saltos de combo para CUALQUIER bando (Humano o BOT).
        Detecta autom芍ticamente qui谷n es el enemigo seg迆n la pieza en (fila, col).
        """
        saltos_encontrados = []
        tipo_pieza = self.MyBoard[fila][col]
        if tipo_pieza == 0: return []

        # 1. Definir qui谷n es el enemigo y las direcciones
        # Si la pieza es blanca (2, 4), el enemigo es rojo (1, 3).
        # Si la pieza es roja (1, 3), el enemigo es blanco (2, 4).
        es_blanca = tipo_pieza in (2, 4)
        enemigos = (1, 3) if es_blanca else (2, 4)

        if tipo_pieza == 2:  # Pe車n blanco: solo sube
            direcciones = [(-1, -1), (-1, 1)]
        elif tipo_pieza == 1:  # Pe車n rojo: solo baja
            direcciones = [(1, -1), (1, 1)]
        else:  # Reinas (3 o 4): todas las direcciones
            direcciones = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for df, dc in direcciones:
            # Regla de No-Retorno
            if vector_prohibido and (df, dc) == vector_prohibido:
                continue

            if tipo_pieza in (3, 4):  # L車GICA DE REINA (Largo alcance)
                f_actual, c_actual = fila + df, col + dc
                enemigo_detectado = None
                while 0 <= f_actual < 8 and 0 <= c_actual < 8:
                    val_celda = self.MyBoard[f_actual][c_actual]
                    if not enemigo_detectado:
                        if val_celda in enemigos:
                            enemigo_detectado = (f_actual, c_actual)
                        elif val_celda != 0:  # Choc車 con aliada
                            break
                    else:
                        if val_celda == 0:
                            saltos_encontrados.append((f_actual, c_actual))
                        else:  # Bloqueado tras el enemigo
                            break
                    f_actual += df
                    c_actual += dc
            else:  # L車GICA DE PE車N (Corto alcance)
                f_int, c_int = fila + df, col + dc
                f_s, c_s = fila + (df * 2), col + (dc * 2)
                if 0 <= f_s < 8 and 0 <= c_s < 8:
                    if self.MyBoard[f_int][c_int] in enemigos and self.MyBoard[f_s][c_s] == 0:
                        saltos_encontrados.append((f_s, c_s))

        return saltos_encontrados

    def iniciar_cuenta_regresiva_combo(self, f_infractora, c_infractora, saltos_omitidos):
        """NUEVO: Inicializa el reloj de 3 segundos para continuar el combo."""
        self.interrumpir_timers_combo()

        # Configurar las piezas que van a parpadear si se agota el tiempo
        self.piezas_a_parpadear = [(f_infractora, c_infractora)]
        # Buscamos qu谷 piezas enemigas se salvaron en las diagonales omitidas
        for f_s, c_s in saltos_omitidos:
            paso_f = 1 if f_s > f_infractora else -1
            paso_c = 1 if c_s > c_infractora else -1
            f_scan, c_scan = f_infractora + paso_f, c_infractora + paso_c
            while f_scan != f_s and c_scan != c_s:
                if self.MyBoard[f_scan][c_scan] in (1, 3):
                    self.piezas_a_parpadear.append((f_scan, c_scan))
                    break
                f_scan += paso_f
                c_scan += paso_c

        # Crear y arrancar el temporizador de cuenta regresiva de 3000ms
        self.timer_oportunidad = QTimer(self)
        self.timer_oportunidad.setSingleShot(True)
        self.timer_oportunidad.timeout.connect(self.aplicar_castigo_omision)
        self.timer_oportunidad.start(3000)

    def alternar_color_parpadeo(self):
        """NUEVO: Alterna el estado visual del color cada 200ms para simular el parpadeo."""
        self.color_parpadeo_activo = not self.color_parpadeo_activo
        self.tablero.update()

    def aplicar_castigo_omision(self):
        """NUEVO: Detona la animaci車n de 2 segundos tras agotarse el tiempo de oportunidad."""
        self.en_penalizacion_parpadeo = True
        self.status_bar.showMessage("?? ?TIEMPO AGOTADO! Penalizaci車n por omitir captura m迆ltiple.")

        # Temporizador r芍pido de 200ms para alternar colores de advertencia
        self.timer_ciclo_color = QTimer(self)
        self.timer_ciclo_color.timeout.connect(self.alternar_color_parpadeo)
        self.timer_ciclo_color.start(200)

        # Temporizador de 2 segundos que frena la animaci車n y borra la pieza
        self.timer_parpadeo = QTimer(self)
        self.timer_parpadeo.setSingleShot(True)
        self.timer_parpadeo.timeout.connect(self.concluir_castigo_y_ceder_turno)
        self.timer_parpadeo.start(2000)

    def concluir_castigo_y_ceder_turno(self):
        """NUEVO: Borra la pieza infractora de la matriz y pasa el turno al BOT."""
        if self.piezas_a_parpadear:
            f_inf, c_inf = self.piezas_a_parpadear[0]
            # Soplado reglamentario: La ficha del jugador se elimina de la matriz
            self.MyBoard[f_inf][c_inf] = 0
            self.status_bar.showMessage(f"Ficha penalizada y eliminada en ({f_inf}, {c_inf}). Turno del BOT.")

        # Limpiar estados de animaci車n y combo
        self.interrumpir_timers_combo()
        self.en_combo_captura = False
        self.pieza_en_combo = None
        self.pieza_seleccionada = None
        self.movimientos_validos.clear()

        self.tablero.update()
        self.cambiar_turno("BOT")

    def interrumpir_timers_combo(self):
        """NUEVO: Apaga de forma segura todos los relojes activos."""
        if hasattr(self, 'timer_oportunidad') and self.timer_oportunidad and self.timer_oportunidad.isActive():
            self.timer_oportunidad.stop()
        if hasattr(self, 'timer_ciclo_color') and self.timer_ciclo_color and self.timer_ciclo_color.isActive():
            self.timer_ciclo_color.stop()
        if hasattr(self, 'timer_parpadeo') and self.timer_parpadeo and self.timer_parpadeo.isActive():
            self.timer_parpadeo.stop()
        self.en_penalizacion_parpadeo = False
        self.color_parpadeo_activo = True

    def reiniciar_partida(self):
        """Detiene de inmediato las penalizaciones en curso y limpia el tablero a su estado inicial."""
        # 1. Seguridad: Detener todos los timers as赤ncronos para evitar soplados residuales
        self.interrumpir_timers_combo()

        # 2. Resetear variables de control l車gico de turnos y combos
        self.game_active = True
        self.turno_actual = "HUMANO"
        self.pieza_seleccionada = None
        self.movimientos_validos.clear()
        self.en_combo_captura = False
        self.pieza_en_combo = None
        self.ultimo_vector_salto = None
        self.en_penalizacion_parpadeo = False
        self.color_parpadeo_activo = True
        self.piezas_a_parpadear.clear()

        # 3. Resetear contadores de tablas, sem芍foro, soplado selectivo y memoria de partida
        self.bot_esta_moviendo = False
        self.contador_movimientos_tablas = 0
        self.historial_posiciones.clear()
        self.esperando_eleccion_soplado = False
        self.candidatos_soplado_bot.clear()
        self.datos_cierre_turno_bot = None
        self.cola_pasos_combo_bot.clear()
        self.estados_partida_actual.clear()
        self.pila_deshacer.clear()

        # 4. Restaurar el control de checkboxes del jugador
        self.chk_forzar.setEnabled(True)
        self.chk_soplado.setEnabled(True)
        self.chk_bot_forzar.setEnabled(False)
        self.chk_bot_soplado.setEnabled(False)

        # 5. Vaciar y regenerar la matriz de juego 8x8 con la configuraci車n reglamentaria
        self.MyBoard = [[0 for _ in range(8)] for _ in range(8)]
        self.init_board_setup()

        # 6. Actualizar contadores visuales (0 / 12) y refrescar los lienzos
        self.actualizar_contadores_interfaz()
        self.tablero.update()

        # 7. Notificar en la barra de estado
        self.status_bar.showMessage("Partida reiniciada con 谷xito. Tu turno (Fichas Blancas).")

    def guardar_instantanea_undo(self):
        """Guarda una foto completa del estado antes de que el jugador mueva."""
        instantanea = {
            "board": copy.deepcopy(self.MyBoard),
            "tablas": self.contador_movimientos_tablas,
            "historial_pos": copy.deepcopy(self.historial_posiciones),
            "estados_ia": list(self.estados_partida_actual)
        }
        self.pila_deshacer.append(instantanea)

    def deshacer_ultima_jugada(self):
        """Retrocede al estado anterior al 迆ltimo turno del jugador."""
        if not self.pila_deshacer:
            self.status_bar.showMessage("?? No hay jugadas anteriores para deshacer.")
            return

        # Detener cualquier timer, animaci車n o combo activo
        self.interrumpir_timers_combo()
        self.bot_esta_moviendo = False
        self.en_combo_captura = False
        self.pieza_en_combo = None
        self.pieza_seleccionada = None
        self.movimientos_validos.clear()
        self.esperando_eleccion_soplado = False
        self.candidatos_soplado_bot.clear()
        self.datos_cierre_turno_bot = None
        self.cola_pasos_combo_bot.clear()

        # Restaurar la 迆ltima instant芍nea guardada
        estado = self.pila_deshacer.pop()
        self.MyBoard = estado["board"]
        self.contador_movimientos_tablas = estado["tablas"]
        self.historial_posiciones = estado["historial_pos"]
        self.estados_partida_actual = estado["estados_ia"]

        self.game_active = True
        self.turno_actual = "HUMANO"
        self.chk_forzar.setEnabled(True)
        self.chk_soplado.setEnabled(True)
        self.chk_bot_forzar.setEnabled(False)
        self.chk_bot_soplado.setEnabled(False)

        self.actualizar_contadores_interfaz()
        self.tablero.update()
        self.status_bar.showMessage(f"? Jugada deshecha. Quedan {len(self.pila_deshacer)} pasos en historial.")

    def actualizar_reglasbox(self):
        """Sincroniza el estado de los componentes visuales con el motor de juego."""
        self.regla_forzar_captura = self.chk_forzar.isChecked()
        self.regla_soplado_automatico = self.chk_soplado.isChecked()
        self.regla_bot_forzar = self.chk_bot_forzar.isChecked()
        self.regla_bot_soplado = self.chk_bot_soplado.isChecked()

    def obtener_todas_las_piezas_con_captura_humano(self):
        """v1.9.2: Escaneo global con soporte de 'Rayo de Reina' para capturas obligatorias."""
        piezas_con_salto = []
        for f in range(8):
            for c in range(8):
                # Solo analizamos piezas blancas (2: pe車n, 4: reina)
                if self.MyBoard[f][c] in (2, 4):
                    # Usamos nuestra funci車n universal que ya tiene la l車gica de Rayos
                    saltos = self.calcular_saltos_continuos(f, c)
                    if saltos:
                        piezas_con_salto.append((f, c))
        return piezas_con_salto

    def analizar_y_calibrar_cerebro_bot(self):
        """
        NUEVO: Capa de Inteligencia Artificial Psicol車gica.
        El BOT eval迆a el tablero y decide si le conviene forzar capturas o arriesgar.
        """
        vivas_rojas = 0
        vivas_blancas = 0
        for f in range(8):
            for c in range(8):
                if self.MyBoard[f][c] in (1, 3):
                    vivas_rojas += 1
                elif self.MyBoard[f][c] in (2, 4):
                    vivas_blancas += 1

        # ESTRATEGIA A: Si el BOT va perdiendo en piezas, se vuelve "agresivo y tramposo"
        if vivas_rojas < vivas_blancas:
            # Apaga 'Forzar Captura' para permitirse hacer movimientos trampa y sacrificios
            self.chk_bot_forzar.setChecked(False)
            # Mantiene el soplado activo para castigar al humano si se conf赤a
            self.chk_bot_soplado.setChecked(True)
            self.status_bar.showMessage("?? El BOT nota desventaja y cambia a modo: T芍CTICA CL芍SICA.")

        # ESTRATEGIA B: Si el BOT va ganando o est芍n empatados, juega estricto y seguro
        else:
            # Juega modo torneo estricto, no regala nada y obliga a cumplir la ley
            self.chk_bot_forzar.setChecked(True)
            self.chk_bot_soplado.setChecked(True)
            self.status_bar.showMessage("?? El BOT mantiene el control en modo: REGLAMENTO DE TORNEO.")

        # Sincronizamos las variables l車gicas con los clicks autom芍ticos del BOT
        self.actualizar_reglasbox()

    def cambiar_dificultad_bot(self, nivel):
        """Sincroniza el nivel elegido y commuta visualmente los botones de la UI."""
        self.nivel_dificultad_bot = nivel
        self.btn_nv1.setChecked(nivel == 1)
        self.btn_nv2.setChecked(nivel == 2)
        self.btn_nv3.setChecked(nivel == 3)

        nombres = {1: "PRINCIPIANTE", 2: "INTERMEDIO", 3: "MAESTRO ??"}
        self.status_bar.showMessage(f"?? Cerebro del BOT calibrado en modo: {nombres[nivel]}")

    def evaluar_tablero(self, tablero):
        """v2.9: Evaluaci車n posicional, control central, coronaci車n e im芍n de caza en finales."""
        puntuacion = 0.0
        piezas_bot = []
        piezas_humano = []

        for f in range(8):
            for c in range(8):
                pieza = tablero[f][c]
                if pieza == 0:
                    continue

                if pieza in (1, 3):
                    piezas_bot.append((f, c, pieza))
                else:
                    piezas_humano.append((f, c, pieza))

                # --- PIEZAS DEL BOT (ROJAS - MAXIMIZAR) ---
                if pieza == 1:  # Pe車n BOT (baja de 0 a 7)
                    puntuacion += 5.0
                    puntuacion += f * 0.45  # Incentiva avanzar hacia la coronaci車n
                    if 2 <= c <= 5 and 2 <= f <= 5:
                        puntuacion += 0.6   # Control del centro del tablero
                    if f == 0:
                        puntuacion += 0.8   # Escudo defensivo en fila base (evita coronaci車n rival)

                elif pieza == 3:  # Reina BOT
                    puntuacion += 15.0
                    if 1 <= f <= 6 and 1 <= c <= 6:
                        puntuacion += 1.0   # Reinas activas lejos de los bordes

                # --- PIEZAS DEL HUMANO (BLANCAS - MINIMIZAR) ---
                elif pieza == 2:  # Pe車n Humano (sube de 7 a 0)
                    puntuacion -= 5.0
                    puntuacion -= (7 - f) * 0.45
                    if 2 <= c <= 5 and 2 <= f <= 5:
                        puntuacion -= 0.6
                    if f == 7:
                        puntuacion -= 0.8

                elif pieza == 4:  # Reina Humana
                    puntuacion -= 15.0
                    if 1 <= f <= 6 and 1 <= c <= 6:
                        puntuacion -= 1.0

        # --- MODULADOR DE AGRESIVIDAD E IM芍N DE CAZA ---
        total_piezas = len(piezas_bot) + len(piezas_humano)

        # 1. Si el BOT va ganando, premia reducir piezas (simplificar hacia la victoria)
        if len(piezas_bot) > len(piezas_humano):
            puntuacion += (12 - len(piezas_humano)) * 0.35

        # 2. En finales cerrados (<= 6 piezas), si el BOT tiene ventaja, acorrala al rival
        if total_piezas <= 6 and len(piezas_bot) >= len(piezas_humano) and piezas_humano:
            for fb, cb, tipo_b in piezas_bot:
                if tipo_b == 3:  # Las Reinas cazan activamente
                    dist_min = min(abs(fb - fh) + abs(cb - ch) for fh, ch, _ in piezas_humano)
                    puntuacion -= dist_min * 0.25  # Penaliza estar lejos del enemigo
                # --- MEMORIA EXPERIENCIAL (LO QUE HA APRENDIDO DE TI) ---

        huella = self.obtener_huella_compacta(tablero)
        if huella in self.memoria_aprendida:
            puntuacion += self.memoria_aprendida[huella]

        return puntuacion

    def minimax(self, tablero, profundidad, alfa, beta, es_maximizando):
        if profundidad == 0:
            return self.evaluar_tablero(tablero)

        bando = "BOT" if es_maximizando else "HUMANO"
        movs = self.obtener_todos_los_movimientos(tablero, bando)

        # Si un bando se queda sin movimientos en la simulaci車n, es derrota/victoria absoluta
        if not movs:
            return -1000 - profundidad if es_maximizando else 1000 + profundidad

        # Ordenar capturas (priorizando combos m芍s largos) para acelerar la poda Alfa-Beta
        movs.sort(key=lambda m: -len(m[3]) if m[2] == "CAPTURA" else 1)

        if es_maximizando:
            max_eval = float('-inf')
            for m in movs:
                clon_interno = [fil[:] for fil in tablero]
                self.ejecutar_movimiento_virtual(clon_interno, m, bando)
                ev = self.minimax(clon_interno, profundidad - 1, alfa, beta, False)
                max_eval = max(max_eval, ev)
                alfa = max(alfa, ev)
                if beta <= alfa:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for m in movs:
                clon_interno = [fil[:] for fil in tablero]
                self.ejecutar_movimiento_virtual(clon_interno, m, bando)
                ev = self.minimax(clon_interno, profundidad - 1, alfa, beta, True)
                min_eval = min(min_eval, ev)
                beta = min(beta, ev)
                if beta <= alfa:
                    break
            return min_eval

    def obtener_todos_los_movimientos(self, tablero, bando, solo_capturas=False):
        """v3.1: Genera movimientos at車micos incluyendo cadenas completas de captura."""
        capturas = []
        simples = []
        valores = (1, 3) if bando == "BOT" else (2, 4)

        for f in range(8):
            for c in range(8):
                if tablero[f][c] in valores:
                    cadenas = self.explorar_cadenas_captura(tablero, f, c)
                    for ruta in cadenas:
                        dest_final = ruta[-1][0]
                        # Paquete: ((orig), (dest_final), "CAPTURA", [(parada1, comida1), ...])
                        capturas.append(((f, c), dest_final, "CAPTURA", ruta))

                    if not solo_capturas:
                        pasos = self.obtener_pasos_desde_tablero(f, c, tablero)
                        for p in pasos:
                            simples.append(((f, c), p, "SIMPLE", []))

        if solo_capturas:
            return capturas

        if capturas:
            return capturas + simples if (bando == "BOT" and not self.regla_bot_forzar) else capturas
        return simples

    def explorar_cadenas_captura(self, tablero, f_actual, c_actual, vector_prohibido=None, ruta_actual=None):
        """
        v3.1: Construye recursivamente todas las rutas completas de captura (combos de 1, 2, 3+ saltos)
        respetando la Regla de No-Retorno y la Coronaci車n Pasiva al llegar al borde.
        Devuelve una lista de rutas, donde cada ruta es [(destino_salto, pieza_comida), ...].
        """
        if ruta_actual is None:
            ruta_actual = []

        pieza = tablero[f_actual][c_actual]
        saltos = self.obtener_saltos_desde_tablero(f_actual, c_actual, tablero, vector_prohibido)

        if not saltos:
            return [ruta_actual] if ruta_actual else []

        rutas_completas = []
        for fd, cd in saltos:
            df = 1 if fd > f_actual else -1
            dc = 1 if cd > c_actual else -1
            fi, ci = f_actual + df, c_actual + dc

            if pieza in (3, 4):
                while 0 <= fi < 8 and 0 <= ci < 8 and tablero[fi][ci] == 0:
                    fi += df
                    ci += dc

            # Clonar tablero para simular este salto de la cadena
            clon = [fila[:] for fila in tablero]
            clon[fd][cd] = pieza
            clon[f_actual][c_actual] = 0
            if 0 <= fi < 8 and 0 <= ci < 8:
                clon[fi][ci] = 0

            nueva_ruta = ruta_actual + [((fd, cd), (fi, ci))]

            # Regla oficial: Si un pe車n llega al borde y corona, el combo se detiene inmediatamente
            if (pieza == 1 and fd == 7) or (pieza == 2 and fd == 0):
                rutas_completas.append(nueva_ruta)
            else:
                sub_rutas = self.explorar_cadenas_captura(clon, fd, cd, (-df, -dc), nueva_ruta)
                if sub_rutas:
                    rutas_completas.extend(sub_rutas)
                else:
                    rutas_completas.append(nueva_ruta)

        return rutas_completas

    def ejecutar_movimiento_virtual(self, tablero_clon, mov, bando="BOT"):
        """v3.1: Ejecuta combos completos de captura, coronaci車n y castigo de soplado."""
        (f_o, c_o), (f_d, c_d), tipo, ruta_capturas = mov
        pieza = tablero_clon[f_o][c_o]

        # Auditor赤a previa de m芍xima captura para simular el castigo del soplado
        capturas_previas = self.obtener_todos_los_movimientos(tablero_clon, bando, solo_capturas=True)
        peso_max_previo = max((len(m[3]) for m in capturas_previas), default=0)
        comidas_efectuadas = len(ruta_capturas) if tipo == "CAPTURA" else 0

        tablero_clon[f_d][c_d] = pieza
        tablero_clon[f_o][c_o] = 0

        if tipo == "CAPTURA" and ruta_capturas:
            for _, (fi, ci) in ruta_capturas:
                if 0 <= fi < 8 and 0 <= ci < 8:
                    tablero_clon[fi][ci] = 0

        # Simular soplado si omiti車 captura o hizo un combo menor al m芍ximo obligatorio
        if peso_max_previo > comidas_efectuadas:
            soplado_activo = self.regla_bot_soplado if bando == "BOT" else self.regla_soplado_automatico
            if soplado_activo and capturas_previas:
                # Buscar la pieza infractora de mayor peso
                mejor_infractora = max(capturas_previas, key=lambda m: len(m[3]))[0]
                if mejor_infractora == (f_o, c_o):
                    tablero_clon[f_d][c_d] = 0
                else:
                    fi_inf, ci_inf = mejor_infractora
                    tablero_clon[fi_inf][ci_inf] = 0

        # Coronaci車n virtual (solo si la pieza sobrevivi車 al soplado)
        if tablero_clon[f_d][c_d] == 1 and f_d == 7:
            tablero_clon[f_d][c_d] = 3
        elif tablero_clon[f_d][c_d] == 2 and f_d == 0:
            tablero_clon[f_d][c_d] = 4

    def obtener_pasos_desde_tablero(self, fila, col, tablero):
        """v1.8: Devuelve una lista de destinos posibles para un paso simple (sin saltar)."""
        pasos = []
        pieza = tablero[fila][col]

        # Definir direcciones seg迆n tipo de pieza
        if pieza == 1:  # Pe車n Rojo (BOT): Solo baja
            direcciones = [(1, -1), (1, 1)]
        elif pieza == 2:  # Pe車n Blanco (Humano): Solo sube
            direcciones = [(-1, -1), (-1, 1)]
        else:  # Reinas (3 o 4): Todas las direcciones
            direcciones = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for df, dc in direcciones:
            nf, nc = fila + df, col + dc

            if pieza in (3, 4):  # L車gica de rayo para Reina
                while 0 <= nf < 8 and 0 <= nc < 8 and tablero[nf][nc] == 0:
                    pasos.append((nf, nc))
                    nf += df
                    nc += dc
            else:  # L車gica de paso 迆nico para Pe車n
                if 0 <= nf < 8 and 0 <= nc < 8 and tablero[nf][nc] == 0:
                    pasos.append((nf, nc))

        return pasos

    def ejecutar_movimiento_maestro(self, movimiento_elegido):
        """Traduce la decisi車n del Minimax a la matriz real y maneja capturas/combos."""
        (f_orig, c_orig), (f_dest, c_dest), tipo = movimiento_elegido
        valor_bot = self.MyBoard[f_orig][c_orig]

        if tipo == "CAPTURA":
            # 1. Identificar pieza humana intermedia
            df = 1 if f_dest > f_orig else -1
            dc = 1 if c_dest > c_orig else -1
            f_int, c_int = f_orig + df, c_orig + dc
            while self.MyBoard[f_int][c_int] == 0:  # Para Reinas
                f_int += df;
                c_int += dc

            # 2. Ejecutar captura at車mica
            self.MyBoard[f_orig][c_orig] = 0
            self.MyBoard[f_int][c_int] = 0
            self.MyBoard[f_dest][c_dest] = valor_bot
            self.actualizar_contadores_interfaz()

            # 3. Verificar si el Maestro tiene un combo (recursividad)
            saltos_sig = self.calcular_saltos_continuos(f_dest, c_dest, vector_prohibido=(-df, -dc))
            if saltos_sig:
                self.status_bar.showMessage("?? BOT Maestro calculando combo...")
                self.tablero.update()
                # El Maestro no falla combos, se llama a s赤 mismo para terminar la cadena
                QTimer.singleShot(600, self.ejecutar_turno_bot)
                return
        else:
            # Movimiento simple decidido por inteligencia
            self.MyBoard[f_orig][c_orig] = 0
            self.MyBoard[f_dest][c_dest] = valor_bot

        # Cierre de turno
        self.finalizar_turno_bot(f_dest, c_dest, valor_bot)

    def obtener_clon_sagrado(self):
        """Crea una copia absoluta y desconectada de la matriz de juego."""
        return copy.deepcopy(self.MyBoard)

    def resolver_soplado_inteligente(self, bando_infractor, piezas_infractoras, peso_omitido,
                                     orig_movido=None, dest_movido=None, datos_coronacion=None):
        """
        Resuelve el soplado por omisi車n:
        - Si hay empate contra el BOT: pausa y permite al Humano elegir cu芍l eliminar.
        - Si hay 1 infractora (o es contra el Humano): detona 3s de parpadeo morado antes de borrarla.
        Devuelve True si el turno qued車 pausado (por elecci車n o animaci車n), False si no hubo castigo.
        """
        if not piezas_infractoras:
            return False

        candidatos_reales = []
        for fi, ci in piezas_infractoras:
            if orig_movido and dest_movido and (fi, ci) == orig_movido:
                candidatos_reales.append(dest_movido)
            else:
                candidatos_reales.append((fi, ci))

        # --- CASO A: EL INFRACTOR ES EL BOT ---
        if bando_infractor == "BOT":
            if len(candidatos_reales) == 1:
                f_el, c_el = candidatos_reales[0]
                if self.MyBoard[f_el][c_el] in (1, 3):
                    self.status_bar.showMessage(
                        f"?? ?SOPLADO AL BOT! Ficha en ({f_el}, {c_el}) omiti車 ruta de {peso_omitido} comidas."
                    )
                    self.iniciar_animacion_soplado((f_el, c_el), "HUMANO", datos_coronacion)
                    return True
                return False
            else:
                self.esperando_eleccion_soplado = True
                self.candidatos_soplado_bot = candidatos_reales
                self.status_bar.showMessage(
                    f"?? ?EMPATE DE SOPLADO ({peso_omitido} comidas)! Elige qu谷 ficha del BOT eliminar."
                )
                self.tablero.update()
                return True

        # --- CASO B: EL INFRACTOR ES EL HUMANO ---
        else:
            if len(candidatos_reales) == 1:
                f_el, c_el = candidatos_reales[0]
            else:
                def peligro_ficha_humana(coord):
                    fh, ch = coord
                    val = self.MyBoard[fh][ch]
                    return 100 if val == 4 else (50 + (7 - fh) * 5)

                f_el, c_el = max(candidatos_reales, key=peligro_ficha_humana)

            if self.MyBoard[f_el][c_el] in (2, 4):
                self.status_bar.showMessage(
                    f"?? ?BOBA! Ficha en ({f_el}, {c_el}) penalizada por omitir captura de {peso_omitido} ficha(s)."
                )
                self.iniciar_animacion_soplado((f_el, c_el), "BOT", datos_coronacion)
                return True
            return False

    def cargar_memoria_bot(self):
        """Carga la experiencia acumulada de partidas anteriores desde JSON."""
        if os.path.exists(self.archivo_memoria):
            try:
                with open(self.archivo_memoria, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def guardar_memoria_bot(self, resultado_bot):
        """
        Actualiza los pesos de las posiciones jugadas seg迆n el resultado final:
        resultado_bot: +1.0 (Gan車 BOT), -1.0 (Perdi車 BOT), 0.0 (Tablas)
        """
        if not self.estados_partida_actual:
            return

        tasa_aprendizaje = 0.25
        total_pasos = len(self.estados_partida_actual)

        # Las jugadas m芍s cercanas al final de la partida reciben mayor peso de aprendizaje
        for idx, huella in enumerate(self.estados_partida_actual):
            factor_tiempo = (idx + 1) / total_pasos
            valor_actual = self.memoria_aprendida.get(huella, 0.0)
            nuevo_valor = valor_actual + (tasa_aprendizaje * factor_tiempo * resultado_bot)
            # Limitar entre -5.0 y +5.0 para no cegar al Minimax
            self.memoria_aprendida[huella] = round(max(-5.0, min(5.0, nuevo_valor)), 3)

        try:
            with open(self.archivo_memoria, "w", encoding="utf-8") as f:
                json.dump(self.memoria_aprendida, f, indent=2)
        except Exception as e:
            print(f"Error guardando memoria del BOT: {e}")

    def obtener_huella_compacta(self, tablero):
        """Convierte la matriz 8x8 en una cadena 迆nica para indexar en JSON."""
        return "".join(str(celda) for fila in tablero for celda in fila)

    def iniciar_animacion_soplado(self, coord_victima, turno_siguiente, datos_coronacion=None):
        """Hace parpadear en morado la ficha penalizada durante 3 segundos antes de borrarla."""
        self.interrumpir_timers_combo()
        self.en_penalizacion_parpadeo = True
        self.color_parpadeo_activo = True
        self.piezas_a_parpadear = [coord_victima]
        self.pendiente_post_soplado = (coord_victima, turno_siguiente, datos_coronacion)

        self.tablero.update()

        # Parpadeo cada 200ms
        self.timer_ciclo_color = QTimer(self)
        self.timer_ciclo_color.timeout.connect(self.alternar_color_parpadeo)
        self.timer_ciclo_color.start(200)

        # Duraci車n total de 3000ms (3 segundos) antes de eliminar la ficha
        self.timer_parpadeo = QTimer(self)
        self.timer_parpadeo.setSingleShot(True)
        self.timer_parpadeo.timeout.connect(self.finalizar_animacion_soplado)
        self.timer_parpadeo.start(3000)

    def finalizar_animacion_soplado(self):
        """Elimina la ficha tras los 3 segundos de advertencia morada y contin迆a el flujo."""
        datos = getattr(self, "pendiente_post_soplado", None)
        self.interrumpir_timers_combo()

        if not datos:
            return

        (f_el, c_el), turno_siguiente, datos_coronacion = datos
        self.pendiente_post_soplado = None

        # Eliminar la ficha infractora
        if 0 <= f_el < 8 and 0 <= c_el < 8:
            self.MyBoard[f_el][c_el] = 0
        self.actualizar_contadores_interfaz()

        # Si la pieza que movi車 NO fue la eliminada, evaluar si corona
        if datos_coronacion:
            fc, cc, val_c = datos_coronacion
            if (fc, cc) != (f_el, c_el) and self.MyBoard[fc][cc] == val_c:
                self.evaluar_coronacion(fc, cc, val_c)

        self.tablero.update()

        if turno_siguiente == "HUMANO":
            self.datos_cierre_turno_bot = None
            self.finalizar_turno_bot()
        else:
            self.cambiar_turno("BOT")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    game = DamasGame()
    game.show()
    sys.exit(app.exec())

def log_uncaught_exceptions(ex_cls, ex, tb):
    text = '{}: {}:\n'.format(ex_cls.__name__, ex)
    text += ''.join(traceback.format_tb(tb))
    print(text)
    # Tambi谷n lo guardamos en un archivo por si la consola se cierra muy r芍pido
    with open("crash_log.txt", "w") as f:
        f.write(text)
    sys.exit(1)

def except_hook(cls, exception, tb):
    """Captura errores de Qt antes de que la ventana colapse."""
    text = "".join(traceback.format_exception(cls, exception, tb))
    print(text)
    # Guarda el error en un archivo de texto por si la consola se cierra
    with open("crash_log.txt", "w") as f:
        f.write(text)
    sys.__excepthook__(cls, exception, tb)

#sys.excepthook = log_uncaught_exceptions

sys.excepthook = except_hook
