import pandas as pd
import random
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os


def procesar_archivo(ruta_archivo, intervalo, progress_bar, status_label, btn_procesar, root):
    try:
        btn_procesar.config(state="disabled")
        progress_bar['value'] = 0

        # Load CSV
        status_label.config(text="Cargando archivo...")
        root.update()

        df = pd.read_csv(ruta_archivo, encoding='utf-8')

        # Rename columns
        df = df.rename(columns={
            'SystemTimestamp': 'Timestamp',
            'LedState': 'Flags',
            'G0': 'Region0G',
            'G1': 'Region1G',
            'G2': 'Region2G'
        })

        # Delete unnecessary columns and remove first minute
        df.drop(columns=['ComputerTimestamp'], inplace=True)
        primera_fila_original = df.iloc[0]
        df = df[df['FrameCounter'] > 3599].reset_index(drop=True)
        df['FrameCounter'] = range(len(df))

        frames_por_segundo = 60
        frames_por_intervalo = intervalo * 60 * frames_por_segundo

        max_frame = df['FrameCounter'].max()
        num_intervalos = int(max_frame / frames_por_intervalo) + 1

        # Create output folder next to the input file
        directorio_base = os.path.dirname(ruta_archivo)
        nombre_base = os.path.splitext(os.path.basename(ruta_archivo))[0]
        carpeta_salida = os.path.join(directorio_base, f"{nombre_base}_procesado_{intervalo}min")
        os.makedirs(carpeta_salida, exist_ok=True)

        progress_bar['maximum'] = num_intervalos * 2

        # Process and save each interval
        dataframes = []
        for i in range(num_intervalos):
            inicio = i * frames_por_intervalo
            fin = (i + 1) * frames_por_intervalo
            df_intervalo = df[(df['FrameCounter'] > inicio) & (df['FrameCounter'] <= fin)].copy()
            df_intervalo = df_intervalo.reset_index(drop=True)
            df_intervalo = pd.concat([pd.DataFrame([primera_fila_original]), df_intervalo], ignore_index=True)
            df_intervalo['FrameCounter'] = range(len(df_intervalo))
            df_intervalo['Flags'] = df_intervalo['Flags'].astype(int)
            dataframes.append(df_intervalo)

            nombre_nuevo = os.path.join(carpeta_salida, f'{nombre_base}_procesado{i+1}.csv')
            df_intervalo.to_csv(nombre_nuevo, index=False, encoding='utf-8')

            progress_bar['value'] = i + 1
            status_label.config(text=f"Guardando intervalo {i+1} de {num_intervalos}...")
            root.update()

        # Generate TTL files
        for i, df_intervalo in enumerate(dataframes, start=1):
            timestamps_aleatorios = random.sample(list(df_intervalo['Timestamp']), 4)
            df_ttl = pd.DataFrame({
                'Timestamp': timestamps_aleatorios,
                'TTL': [True] * 4
            })
            nombre_ttl = os.path.join(carpeta_salida, f'TTL_ts0_intervalo{i}.csv')
            df_ttl.to_csv(nombre_ttl, index=False, header=False)

            progress_bar['value'] = num_intervalos + i
            status_label.config(text=f"Generando TTL {i} de {num_intervalos}...")
            root.update()

        status_label.config(text=f"Listo. {num_intervalos} intervalos guardados en:\n{carpeta_salida}")
        messagebox.showinfo(
            "Completado",
            f"Se procesaron {num_intervalos} intervalos de {intervalo} min.\n\nArchivos guardados en:\n{carpeta_salida}"
        )

    except Exception as e:
        messagebox.showerror("Error", f"Ocurrió un error:\n{str(e)}")
        status_label.config(text="Error al procesar el archivo.")

    finally:
        btn_procesar.config(state="normal")


def seleccionar_archivo(entry_ruta):
    ruta = filedialog.askopenfilename(
        title="Seleccionar archivo CSV",
        filetypes=[("Archivos CSV", "*.csv"), ("Todos los archivos", "*.*")]
    )
    if ruta:
        entry_ruta.delete(0, tk.END)
        entry_ruta.insert(0, ruta)


def iniciar_procesamiento(entry_ruta, entry_intervalo, progress_bar, status_label, btn_procesar, root):
    ruta = entry_ruta.get().strip()
    if not ruta:
        messagebox.showwarning("Advertencia", "Por favor selecciona un archivo CSV.")
        return
    if not os.path.isfile(ruta):
        messagebox.showwarning("Advertencia", "El archivo seleccionado no existe.")
        return

    try:
        intervalo = int(entry_intervalo.get().strip())
        if intervalo <= 0:
            raise ValueError
    except ValueError:
        messagebox.showwarning("Advertencia", "El intervalo debe ser un número entero positivo (ej: 10).")
        return

    procesar_archivo(ruta, intervalo, progress_bar, status_label, btn_procesar, root)


def main():
    root = tk.Tk()
    root.title("File splitter by Gerson")
    root.geometry("540x300")
    root.resizable(False, False)

    # File selection
    frame_archivo = tk.LabelFrame(root, text="Archivo CSV", padx=10, pady=8)
    frame_archivo.pack(fill="x", padx=15, pady=(12, 5))

    entry_ruta = tk.Entry(frame_archivo, width=48)
    entry_ruta.pack(side="left", padx=(0, 6))

    tk.Button(
        frame_archivo, text="Buscar...",
        command=lambda: seleccionar_archivo(entry_ruta)
    ).pack(side="left")

    # Interval setting
    frame_config = tk.LabelFrame(root, text="Configuración", padx=10, pady=8)
    frame_config.pack(fill="x", padx=15, pady=5)

    tk.Label(frame_config, text="Intervalo de división (minutos):").pack(side="left")
    entry_intervalo = tk.Entry(frame_config, width=6, justify="center")
    entry_intervalo.insert(0, "10")
    entry_intervalo.pack(side="left", padx=8)

    # Progress
    frame_progreso = tk.LabelFrame(root, text="Progreso", padx=10, pady=8)
    frame_progreso.pack(fill="x", padx=15, pady=5)

    progress_bar = ttk.Progressbar(frame_progreso, length=480, mode='determinate')
    progress_bar.pack()

    status_label = tk.Label(frame_progreso, text="Esperando...", wraplength=480, justify="left")
    status_label.pack(anchor="w", pady=(4, 0))

    # Process button
    btn_procesar = tk.Button(
        root, text="Procesar", width=18, height=2,
        command=lambda: iniciar_procesamiento(
            entry_ruta, entry_intervalo, progress_bar, status_label, btn_procesar, root
        )
    )
    btn_procesar.pack(pady=10)

    root.mainloop()


if __name__ == "__main__":
    main()
