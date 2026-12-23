import calendar
from datetime import date, datetime
import tkinter as tk
from tkinter import messagebox, ttk


class CalculatorAdvanceApp:
    MESES = (
        "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO",
        "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"
    )

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("CALCULATOR ADVANCE PLUS Ver I.")
        self.root.configure(bg="black")

        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.geometry("1024x700")

        # Paleta de colores original
        self.bg_blue = "#0078D7"
        self.bg_teal = "#008080"
        self.fg_white = "white"

        self._configurar_estilos()
        self._crear_menu()
        self._crear_interfaz()
        self._inicializar_valores()

    def _configurar_estilos(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure(
            "Teal.TCombobox",
            fieldbackground=self.bg_teal,
            background=self.bg_teal,
            foreground=self.fg_white,
            arrowcolor=self.fg_white,
            selectbackground=self.bg_teal,
            selectforeground=self.fg_white,
        )

    def _crear_menu(self):
        self.main_menu = tk.Menu(self.root)
        self.root.config(menu=self.main_menu)

        self.archivo_menu = tk.Menu(self.main_menu, tearoff=0)
        self.archivo_menu.add_command(
            label="Nuevo Calculo", accelerator="Ctrl+N", command=self.nuevo_calculo
        )
        self.archivo_menu.add_separator()
        self.archivo_menu.add_command(
            label="Salir", accelerator="Alt+F4", command=self.salir
        )
        self.main_menu.add_cascade(label="Archivo", menu=self.archivo_menu)
        self.main_menu.add_command(label="Acerca de...", command=self.acerca_de)

        self.root.bind("<Control-n>", lambda e: self.nuevo_calculo())
        self.root.bind("<Control-N>", lambda e: self.nuevo_calculo())

    def _crear_interfaz(self):
        # Contenedor principal izquierdo (gbPrincipal)
        self.gb_principal = tk.Frame(
            self.root, bg=self.bg_blue, bd=2, relief="groove", width=537, height=617
        )
        self.gb_principal.place(x=8, y=16)

        # --- FECHA DE NACIMIENTO (gbNacimiento) ---
        self.gb_nacimiento = tk.LabelFrame(
            self.gb_principal,
            text="FECHA DE NACIMIENTO",
            bg=self.bg_blue,
            fg=self.fg_white,
            font=("Verdana", 12, "bold"),
            bd=2,
            relief="groove",
            width=473,
            height=161,
        )
        self.gb_nacimiento.place(x=32, y=30)

        tk.Label(
            self.gb_nacimiento, text="AÑO.", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        ).place(x=60, y=25)
        tk.Label(
            self.gb_nacimiento, text="MES.", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        ).place(x=196, y=25)
        tk.Label(
            self.gb_nacimiento, text="DIA.", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        ).place(x=348, y=25)

        self.var_anio_nac = tk.StringVar()
        self.se_anio_nac = tk.Spinbox(
            self.gb_nacimiento,
            from_=1,
            to=9999,
            textvariable=self.var_anio_nac,
            bg=self.bg_teal,
            fg=self.fg_white,
            buttonbackground=self.bg_teal,
            font=("Verdana", 12),
            width=6,
            command=lambda: self._actualizar_dias(
                self.cb_mes_nac, self.se_anio_nac, self.cb_dia_nac
            ),
        )
        self.se_anio_nac.place(x=52, y=60)
        self.se_anio_nac.bind(
            "<FocusOut>",
            lambda e: self._actualizar_dias(self.cb_mes_nac, self.se_anio_nac, self.cb_dia_nac),
        )

        self.cb_mes_nac = ttk.Combobox(
            self.gb_nacimiento,
            values=self.MESES,
            style="Teal.TCombobox",
            font=("Verdana", 12),
            width=12,
            state="readonly",
        )
        self.cb_mes_nac.place(x=156, y=60)
        self.cb_mes_nac.bind(
            "<<ComboboxSelected>>",
            lambda e: self._actualizar_dias(self.cb_mes_nac, self.se_anio_nac, self.cb_dia_nac),
        )

        self.cb_dia_nac = ttk.Combobox(
            self.gb_nacimiento,
            style="Teal.TCombobox",
            font=("Verdana", 12),
            width=5,
            state="readonly",
        )
        self.cb_dia_nac.place(x=332, y=60)
        # --- FECHA ACTUAL (gbActual) ---
        self.gb_actual = tk.LabelFrame(
            self.gb_principal,
            text="FECHA ACTUAL",
            bg=self.bg_blue,
            fg=self.fg_white,
            font=("Verdana", 12, "bold"),
            bd=2,
            relief="groove",
            width=473,
            height=161,
        )
        self.gb_actual.place(x=32, y=230)

        tk.Label(
            self.gb_actual, text="AÑO.", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        ).place(x=60, y=25)
        tk.Label(
            self.gb_actual, text="MES.", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        ).place(x=196, y=25)
        tk.Label(
            self.gb_actual, text="DIA.", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        ).place(x=348, y=25)

        self.var_anio_act = tk.StringVar()
        self.se_anio_act = tk.Spinbox(
            self.gb_actual,
            from_=1,
            to=9999,
            textvariable=self.var_anio_act,
            bg=self.bg_teal,
            fg=self.fg_white,
            buttonbackground=self.bg_teal,
            font=("Verdana", 12),
            width=6,
            command=lambda: self._actualizar_dias(
                self.cb_mes_act, self.se_anio_act, self.cb_dia_act
            ),
        )
        self.se_anio_act.place(x=52, y=60)
        self.se_anio_act.bind(
            "<FocusOut>",
            lambda e: self._actualizar_dias(self.cb_mes_act, self.se_anio_act, self.cb_dia_act),
        )

        self.cb_mes_act = ttk.Combobox(
            self.gb_actual,
            values=self.MESES,
            style="Teal.TCombobox",
            font=("Verdana", 12),
            width=12,
            state="readonly",
        )
        self.cb_mes_act.place(x=156, y=60)
        self.cb_mes_act.bind(
            "<<ComboboxSelected>>",
            lambda e: self._actualizar_dias(self.cb_mes_act, self.se_anio_act, self.cb_dia_act),
        )

        self.cb_dia_act = ttk.Combobox(
            self.gb_actual,
            style="Teal.TCombobox",
            font=("Verdana", 12),
            width=5,
            state="readonly",
        )
        self.cb_dia_act.place(x=332, y=60)

        # --- BOTONES (gbBotones) ---
        self.gb_botones = tk.Frame(
            self.gb_principal, bg=self.bg_blue, bd=2, relief="groove", width=473, height=121
        )
        self.gb_botones.place(x=32, y=440)

        self.btn_calcular = tk.Button(
            self.gb_botones,
            text="CALCULAR",
            bg=self.bg_teal,
            fg=self.fg_white,
            font=("MS Sans Serif", 11, "bold"),
            width=11,
            height=2,
            command=self.calcular,
        )
        self.btn_calcular.place(x=28, y=35)

        self.btn_nuevo = tk.Button(
            self.gb_botones,
            text="NUEVO",
            bg=self.bg_teal,
            fg=self.fg_white,
            font=("MS Sans Serif", 11, "bold"),
            width=11,
            height=2,
            command=self.nuevo_calculo,
        )
        self.btn_nuevo.place(x=172, y=35)

        self.btn_salir = tk.Button(
            self.gb_botones,
            text="SALIR",
            bg=self.bg_teal,
            fg=self.fg_white,
            font=("MS Sans Serif", 11, "bold"),
            width=11,
            height=2,
            command=self.salir,
        )
        self.btn_salir.place(x=316, y=35)

        # --- PANEL RESULTADOS (gbResultados) ---
        self.gb_resultados = tk.LabelFrame(
            self.root,
            text="RESULTADOS ",
            bg=self.bg_blue,
            fg=self.fg_white,
            font=("MS Sans Serif", 12, "bold"),
            bd=2,
            relief="groove",
            width=401,
            height=617,
        )
        self.gb_resultados.place(x=592, y=16)

        self.lbl_dias_vividos = tk.Label(
            self.gb_resultados, text="", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        )
        self.lbl_edad_desglosada = tk.Label(
            self.gb_resultados, text="", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        )
        self.lbl_horas = tk.Label(
            self.gb_resultados, text="", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        )
        self.lbl_minutos = tk.Label(
            self.gb_resultados, text="", bg=self.bg_blue, fg=self.fg_white,
            font=("Verdana", 12, "bold")
        )

        # --- BARRA DE ESTADO (sbEstado y lblFechaActual) ---
        self.sb_estado = tk.Frame(self.root, bg="black", height=25)
        self.sb_estado.pack(side="bottom", fill="x")

        self.lbl_fecha_actual = tk.Label(
            self.sb_estado,
            text="-",
            bg="black",
            fg=self.fg_white,
            font=("MS Sans Serif", 11, "bold"),
        )
        self.lbl_fecha_actual.pack(side="right", padx=10)
    def _actualizar_dias(self, cb_mes: ttk.Combobox, se_anio: tk.Spinbox, cb_dia: ttk.Combobox):
        mes_texto = cb_mes.get()
        if mes_texto not in self.MESES:
            return

        mes_num = self.MESES.index(mes_texto) + 1
        try:
            anio = int(se_anio.get())
        except ValueError:
            anio = 2000

        _, max_dias = calendar.monthrange(anio, mes_num)
        cb_dia["values"] = [str(d) for d in range(1, max_dias + 1)]

        # Ajustar el día seleccionado si excede los días del nuevo mes (ej. 31 -> 28 en febrero)
        if cb_dia.get() and int(cb_dia.get()) > max_dias:
            cb_dia.set(str(max_dias))

    def _inicializar_valores(self):
        hoy = datetime.now()
        self.var_anio_nac.set("1983")
        self.var_anio_act.set(str(hoy.year))

        mes_actual_nombre = self.MESES[hoy.month - 1]
        self.cb_mes_act.set(mes_actual_nombre)
        self.lbl_fecha_actual.config(
            text=f"{hoy.day} DE {mes_actual_nombre} DEL {hoy.year}"
        )

        self.cb_mes_nac.set("JULIO")
        self._actualizar_dias(self.cb_mes_nac, self.se_anio_nac, self.cb_dia_nac)
        self._actualizar_dias(self.cb_mes_act, self.se_anio_act, self.cb_dia_act)
        self.cb_dia_act.set(str(hoy.day))

    def _obtener_fecha(self, se_anio: tk.Spinbox, cb_mes: ttk.Combobox, cb_dia: ttk.Combobox) -> date:
        anio = int(se_anio.get())
        mes = self.MESES.index(cb_mes.get()) + 1
        dia = int(cb_dia.get())
        return date(anio, mes, dia)

    def calcular(self):
        try:
            fecha_nac = self._obtener_fecha(self.se_anio_nac, self.cb_mes_nac, self.cb_dia_nac)
            fecha_act = self._obtener_fecha(self.se_anio_act, self.cb_mes_act, self.cb_dia_act)
        except ValueError:
            messagebox.showwarning(
                "Datos incompletos", "Por favor selecciona año, mes y día válidos."
            )
            return

        if fecha_act < fecha_nac:
            messagebox.showerror(
                "Rango inválido", "La fecha actual no puede ser anterior a la fecha de nacimiento."
            )
            return

        # Cálculo exacto de días, horas y minutos usando datetime
        dias_vividos = (fecha_act - fecha_nac).days
        horas = dias_vividos * 24
        minutos = horas * 60

        # Cálculo exacto de años cumplidos y días transcurridos desde el último cumpleaños
        anios = fecha_act.year - fecha_nac.year
        try:
            ultimo_cumple = fecha_nac.replace(year=fecha_act.year)
        except ValueError:
            # Manejo de nacidos el 29 de febrero en año actual no bisiesto
            ultimo_cumple = date(fecha_act.year, 2, 28)

        if ultimo_cumple > fecha_act:
            anios -= 1
            try:
                ultimo_cumple = fecha_nac.replace(year=fecha_act.year - 1)
            except ValueError:
                ultimo_cumple = date(fecha_act.year - 1, 2, 28)

        dias_sobrantes = (fecha_act - ultimo_cumple).days

        # Mostrar resultados con formato de miles para mejor lectura
        self.lbl_dias_vividos.config(text=f"Dias Vividos: {dias_vividos:,}")
        if anios == 1 and dias_sobrantes == 0:
            self.lbl_edad_desglosada.config(text="Exactamente 1 Año")
        else:
            self.lbl_edad_desglosada.config(text=f"{anios} Años con {dias_sobrantes} Dias")

        self.lbl_horas.config(text=f"Horas: {horas:,}")
        self.lbl_minutos.config(text=f"Minutos: {minutos:,}")

        self.lbl_dias_vividos.place(x=32, y=35)
        self.lbl_edad_desglosada.place(x=32, y=100)
        self.lbl_horas.place(x=32, y=165)
        self.lbl_minutos.place(x=32, y=230)

    def nuevo_calculo(self):
        self.se_anio_nac.focus_set()
        for lbl in (
            self.lbl_dias_vividos,
            self.lbl_edad_desglosada,
            self.lbl_horas,
            self.lbl_minutos,
        ):
            lbl.place_forget()

    def acerca_de(self):
        messagebox.showinfo(
            "Acerca de...",
            "CALCULATOR ADVANCE PLUS Ver I.\n"
            "Migrado y optimizado de Borland Delphi a Python.",
        )

    def salir(self):
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = CalculatorAdvanceApp(root)
    root.mainloop()
