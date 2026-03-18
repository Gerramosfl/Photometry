# File Splitter by Gerson

**EN** | A GUI tool to split photometry CSV recordings into time intervals, generating TTL files with random timestamps per interval.

**ES** | Herramienta con interfaz gráfica para dividir registros CSV de fotometría en intervalos de tiempo, generando archivos TTL con timestamps aleatorios por intervalo.

---

## Summary / Resumen

**EN:** Takes a photometry CSV file (e.g. from Neurophotometrics), removes the first minute of data (first 3600 frames at 60 fps), renames columns to a standard format, and splits the recording into N-minute intervals. Each interval is saved in its own subfolder with a CSV and a TTL file of 4 random events.

**ES:** Toma un archivo CSV de fotometría (p. ej. de Neurophotometrics), elimina el primer minuto de datos (primeros 3600 frames a 60 fps), renombra las columnas al formato estándar y divide el registro en intervalos de N minutos. Cada intervalo se guarda en su propia subcarpeta con un CSV y un archivo TTL de 4 eventos aleatorios.

---

## Installation / Instalación

### Requirements / Requisitos

- Python 3.7+
- pip

### Dependencies / Dependencias

```bash
pip install pandas
```

> `tkinter` is included with standard Python. No additional installation needed.
>
> `tkinter` viene incluido con Python estándar. No requiere instalación adicional.

---

## Usage / Uso

Run the script directly / Ejecutar el script directamente:

```bash
python dividir_intervalos.py
```

### Steps / Pasos

**EN:**
1. Click **Buscar...** and select the input `.csv` file.
2. Enter the **split interval in minutes** (default: 10).
3. Click **Procesar**.
4. Output files are saved automatically in a folder next to the original file.

**ES:**
1. Hacer clic en **Buscar...** y seleccionar el archivo `.csv` de entrada.
2. Ingresar el **intervalo de división en minutos** (por defecto: 10).
3. Hacer clic en **Procesar**.
4. Los archivos generados se guardan automáticamente en una carpeta junto al archivo original.

---

## Output Structure / Estructura de salida

Given `registro.csv` with a 10-minute interval / Dado `registro.csv` con intervalo de 10 min:

```
registro_procesado_10min/
├── intervalo1/
│   ├── registro_procesado1.csv
│   └── TTL_ts0_intervalo1.csv
├── intervalo2/
│   ├── registro_procesado2.csv
│   └── TTL_ts0_intervalo2.csv
└── ...
```

---

## Technical Details / Detalles Técnicos

### Column Renaming / Renombrado de columnas

| Original column / Columna original | Renamed to / Renombrada a |
|-------------------------------------|---------------------------|
| `SystemTimestamp`                   | `Timestamp`               |
| `LedState`                          | `Flags`                   |
| `G0`                                | `Region0G`                |
| `G1`                                | `Region1G`                |
| `G2`                                | `Region2G`                |

- `ComputerTimestamp` column is dropped / La columna `ComputerTimestamp` se elimina.
- First **3600 frames** (first minute at 60 fps) are discarded / Se descartan los primeros **3600 frames** (primer minuto a 60 fps).
- `FrameCounter` is reset to 0 after trimming / El `FrameCounter` se reinicia desde 0 tras el recorte.

### Interval Splitting / División en intervalos

- Sampling rate / Tasa de muestreo: **60 frames/second (fps)**.
- Frames per interval / Frames por intervalo: `interval_min × 60 s × 60 fps`.
- The original first row (system metadata) is prepended to each interval to maintain compatibility with downstream analysis software / La primera fila original (metadatos del sistema) se antepone a cada intervalo para mantener compatibilidad con el software de análisis posterior.
- `FrameCounter` restarts from 0 in each interval / El `FrameCounter` se reinicia desde 0 en cada intervalo.

### TTL File / Archivo TTL

Each subfolder contains a `TTL_ts0_intervaloN.csv` file with **4 randomly sampled timestamps** from that interval, with value `True` in the `TTL` column. Saved without column headers.

Cada subcarpeta contiene un archivo `TTL_ts0_intervaloN.csv` con **4 timestamps aleatorios** del intervalo correspondiente, con valor `True` en la columna `TTL`. Se guarda sin encabezado de columnas.

### GUI / Interfaz gráfica

Built with `tkinter`. Includes a real-time progress bar and status label. The **Procesar** button is disabled during processing to prevent concurrent executions.

Construida con `tkinter`. Incluye barra de progreso y etiqueta de estado en tiempo real. El botón **Procesar** se deshabilita durante el procesamiento para evitar ejecuciones concurrentes.
