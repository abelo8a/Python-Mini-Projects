from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk


class CalculatorAgeApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("CALCULATOR ADVANCE PLUS Ver I.")
        self.root.configure(bg="black")

        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.geometry("1024x700")

        # Variables globales del algoritmo original
        self.c = 0
        self.c2 = 0
        self.res = 0
        self.sum = 0
        self.sum2 = 0
        self.sum3 = 0
        self.an = 0
        self.aa = 0
        self.cy = 0
        self.sdias = 0
        self.tot = 0
        self.hr = 0
        self.min = 0

        # Colores equivalentes a Delphi
        self.bg_blue = "#0078D7"
        self.bg_teal = "#008080"
        self.fg_white = "white"

        self.meses = [
            "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO",
            "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"
        ]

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

        self._crear_menu()
        self._crear_interfaz()
        self.form_create()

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
            command=self.se_anio_nac_exit,
        )
        self.se_anio_nac.place(x=52, y=60)
        self.se_anio_nac.bind("<FocusOut>", lambda e: self.se_anio_nac_exit())

        self.cb_mes_nac = ttk.Combobox(
            self.gb_nacimiento,
            values=self.meses,
            style="Teal.TCombobox",
            font=("Verdana", 12),
            width=12,
        )
        self.cb_mes_nac.place(x=156, y=60)
        self.cb_mes_nac.bind("<<ComboboxSelected>>", lambda e: self.cb_mes_nac_exit())
        self.cb_mes_nac.bind("<FocusOut>", lambda e: self.cb_mes_nac_exit())

        self.cb_dia_nac = ttk.Combobox(
            self.gb_nacimiento,
            style="Teal.TCombobox",
            font=("Verdana", 12),
            width=5,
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
            command=self.se_anio_act_exit,
        )
        self.se_anio_act.place(x=52, y=60)
        self.se_anio_act.bind("<FocusOut>", lambda e: self.se_anio_act_exit())

        self.cb_mes_act = ttk.Combobox(
            self.gb_actual,
            values=self.meses,
            style="Teal.TCombobox",
            font=("Verdana", 12),
            width=12,
        )
        self.cb_mes_act.place(x=156, y=60)
        self.cb_mes_act.bind("<<ComboboxSelected>>", lambda e: self.cb_mes_act_exit())
        self.cb_mes_act.bind("<FocusOut>", lambda e: self.cb_mes_act_exit())

        self.cb_dia_act = ttk.Combobox(
            self.gb_actual,
            style="Teal.TCombobox",
            font=("Verdana", 12),
            width=5,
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
            command=self.btn_calcular_click,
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
            command=self.btn_nuevo_click,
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

        # --- BARRA DE ESTADO INFERIOR (sbEstado y lblFechaActual) ---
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
        mes = cb_mes.get()
        if mes == "":
            return

        if mes in ["ENERO", "MARZO", "MAYO", "JULIO", "AGOSTO", "OCTUBRE", "DICIEMBRE"]:
            max_dias = 31
        elif mes in ["ABRIL", "JUNIO", "SEPTIEMBRE", "NOVIEMBRE"]:
            max_dias = 30
        elif mes == "FEBRERO":
            try:
                bisiesto = int(se_anio.get()) % 4
            except ValueError:
                bisiesto = 1
            max_dias = 29 if bisiesto == 0 else 28
        else:
            return

        cb_dia["values"] = [str(i) for i in range(1, max_dias + 1)]

    def form_create(self):
        self.var_anio_nac.set("1983")
        present = datetime.now()
        year = present.year
        month = present.month
        day = present.day

        self.var_anio_act.set(str(year))
        mes_nombre = self.meses[month - 1]
        self.cb_mes_act.set(mes_nombre)
        self.lbl_fecha_actual.config(text=f"{day} DE {mes_nombre} DEL {year}")

        self.cb_mes_nac.set("JULIO")
        self._actualizar_dias(self.cb_mes_nac, self.se_anio_nac, self.cb_dia_nac)
        self._actualizar_dias(self.cb_mes_act, self.se_anio_act, self.cb_dia_act)
        self.cb_dia_act.set(str(day))

    def cb_mes_nac_exit(self):
        self._actualizar_dias(self.cb_mes_nac, self.se_anio_nac, self.cb_dia_nac)

    def se_anio_nac_exit(self):
        self._actualizar_dias(self.cb_mes_nac, self.se_anio_nac, self.cb_dia_nac)

    def cb_mes_act_exit(self):
        self._actualizar_dias(self.cb_mes_act, self.se_anio_act, self.cb_dia_act)

    def se_anio_act_exit(self):
        self._actualizar_dias(self.cb_mes_act, self.se_anio_act, self.cb_dia_act)

    def btn_calcular_click(self):
        dias_acum_normal = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
        dias_acum_bisiesto = (0, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335)
        dias_mes_normal = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
        dias_mes_bisiesto = (31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

        self.res = 0
        self.sum = 0
        self.sum2 = 0
        self.sum3 = 0
        self.cy = 0
        self.sdias = 0
        self.tot = 0

        try:
            anio_nac = int(self.se_anio_nac.get())
            anio_act = int(self.se_anio_act.get())
            dia_nac = int(self.cb_dia_nac.get())
            dia_act = int(self.cb_dia_act.get())
            idx_mes_nac = self.meses.index(self.cb_mes_nac.get())
            idx_mes_act = self.meses.index(self.cb_mes_act.get())
        except ValueError:
            messagebox.showwarning("Datos incompletos", "Por favor selecciona año, mes y día válidos.")
            return

        if anio_nac == anio_act:
            self.c = anio_nac % 4
            self.res = dia_act - dia_nac
            if self.c == 0:
                self.sum2 = (dias_acum_bisiesto[idx_mes_act] - dias_acum_bisiesto[idx_mes_nac]) + self.res
            else:
                self.sum2 = (dias_acum_normal[idx_mes_act] - dias_acum_normal[idx_mes_nac]) + self.res

            self.tot = self.sum2
            self.lbl_dias_vividos.config(text=f"Dias Vividos: {self.tot}")

            if (self.c == 0 and self.sum2 == 366) or (self.c != 0 and self.sum2 == 365):
                self.lbl_edad_desglosada.config(text="Exactamente 1 Año")
            else:
                self.lbl_edad_desglosada.config(text=f"0 Años con {self.sum2} Dias")

            self.hr = self.sum2 * 24
            self.min = self.hr * 60
        else:
            self.c = anio_nac % 4
            if self.c == 0:
                self.sum = (dias_mes_bisiesto[idx_mes_nac] - dia_nac) + (
                    366 - dias_acum_bisiesto[idx_mes_nac] - dias_mes_bisiesto[idx_mes_nac]
                )
                self.sum2 = dias_acum_bisiesto[idx_mes_act] + dia_act
            else:
                self.sum = (dias_mes_normal[idx_mes_nac] - dia_nac) + (
                    365 - dias_acum_normal[idx_mes_nac] - dias_mes_normal[idx_mes_nac]
                )
                self.sum2 = dias_acum_normal[idx_mes_act] + dia_act

            self.an = anio_nac + 1
            self.aa = anio_act - 1
            while self.an <= self.aa:
                self.cy += 1
                if (self.an % 4) == 0:
                    self.sum3 += 366
                else:
                    self.sum3 += 365
                self.an += 1

            self.tot = self.sum + self.sum2 + self.sum3
            self.sdias = self.sum + self.sum2
            self.c = self.sdias % 365
            self.c2 = self.sdias // 365
            self.cy = self.cy + self.c2

            self.lbl_dias_vividos.config(text=f"Dias Vividos: {self.tot}")
            self.lbl_edad_desglosada.config(text=f"{self.cy} Años con {self.c} Dias")
            self.hr = self.tot * 24
            self.min = self.hr * 60

        self.lbl_horas.config(text=f"Horas: {self.hr}")
        self.lbl_minutos.config(text=f"Minutos: {self.min}")

        self.lbl_dias_vividos.place(x=32, y=35)
        self.lbl_edad_desglosada.place(x=32, y=100)
        self.lbl_horas.place(x=32, y=165)
        self.lbl_minutos.place(x=32, y=230)

    def btn_nuevo_click(self):
        self.res = 0
        self.sum = 0
        self.sum2 = 0
        self.sum3 = 0
        self.cy = 0
        self.sdias = 0
        self.tot = 0
        self.se_anio_nac.focus_set()
        self.lbl_dias_vividos.place_forget()
        self.lbl_edad_desglosada.place_forget()
        self.lbl_horas.place_forget()
        self.lbl_minutos.place_forget()

    def nuevo_calculo(self):
        self.btn_nuevo_click()

    def acerca_de(self):
        messagebox.showinfo(
            "Acerca de...",
            "CALCULATOR ADVANCE PLUS Ver I.\nMigrado de Borland Delphi a Python.",
        )

    def salir(self):
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = CalculatorAgeApp(root)
    root.mainloop()
