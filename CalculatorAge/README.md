# Calculator Advance Plus (Age Calculator)

![Vista previa de Calculator Advance Plus](images/calculator-age-preview.png)


Aplicación de escritorio para el cálculo exacto de edad cronológica a partir de la fecha de nacimiento y una fecha de referencia. Calcula el total de **días vividos**, **años cumplidos con días sobrantes**, **horas** y **minutos** transcurridos.

## Historia del Proyecto (Modernización Legacy)

Este proyecto forma parte de un ejercicio de rescate y modernización de software clásico:

1. **Origen en Borland Delphi (Legacy):** Desarrollado originalmente como aplicación de escritorio en Windows utilizando componentes visuales de terceros (*LMD Tools*) y lógica manual de calendario.
2. **Rescate y Refactorización en Lazarus (`Lazarus-Refactored/`):** Se migró el proyecto a **Lazarus IDE**, reemplazando los componentes comerciales obsoletos por controles estándar (`LCL`) y refactorizando el código fuente de más de **2,300 líneas** a **~210 líneas** mediante tablas constantes y reutilización de métodos.
3. **Migración y Optimización en Python (`CalculatorAge.py`):** Se reescribió la aplicación en **Python** con **Tkinter**, conservando la estética retro original (fondo negro, paneles azules y controles verde azulado) y optimizando el motor de cálculo con las librerías estándar `datetime` y `calendar` para garantizar precisión total en años bisiestos.

## Estructura de la Carpeta

```text
CalculatorAge/
├── CalculatorAge.py         # Versión principal optimizada en Python (Tkinter)
├── README.md                # Documentación del proyecto
└── Lazarus-Refactored/      # Versión refactorizada en Object Pascal (Lazarus)
    ├── Lightning2.ico
    ├── Project1.lpi
    ├── Project1.lpr
    ├── Project1.res
    ├── Unit1.lfm
    └── Unit1.pas
```

## Requisitos y Ejecución

### Versión en Python (Recomendada)
No requiere instalar librerías externas; funciona con la biblioteca estándar de Python 3:

```bash
python CalculatorAge.py
```

### Versión en Lazarus / FreePascal
1. Abre **Lazarus IDE**.
2. Selecciona **Proyecto > Abrir proyecto...** y elige `Lazarus-Refactored/Project1.lpi`.
3. Presiona `F9` para compilar y ejecutar.

## Características Principales

* **Detección automática de fecha actual:** Carga la fecha del sistema al iniciar y la muestra en la barra de estado inferior.
* **Ajuste dinámico de días por mes:** Actualiza automáticamente los días disponibles (28, 29, 30 o 31) según el mes y año seleccionado, contemplando años bisiestos.
* **Validación de rangos:** Evita cálculos con fechas incompletas o fechas de referencia anteriores al nacimiento.
* **Atajos de teclado:** Presiona `Ctrl + N` para limpiar los resultados e iniciar un nuevo cálculo.
