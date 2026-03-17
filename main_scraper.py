import customtkinter as ctk
import pandas as pd
import os, threading, requests
from PIL import Image
from io import BytesIO
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import importlib

ctk.set_appearance_mode("dark")


def _find_executor():
    """Buscar dinámicamente una función `ejecutar_proyecto_1` en módulos candidatos.
    Esto evita importaciones a nivel de módulo y rompe ciclos de importación.
    """
    candidates = [
        'scraper', 'runner', 'ejecutor', 'scraper_main',
        'main', 'gui_scraper', 'gui_pro', 'main_scraper'
    ]
    for mod in candidates:
        try:
            m = importlib.import_module(mod)
            func = getattr(m, 'ejecutar_proyecto_1', None)
            if callable(func):
                return func
        except Exception:
            continue
    return None

# ejecutar_proyecto_1(url):
# Explica: Stub seguro que valida si ya hay datos generados para mostrar en la UI.
# Parámetros: url (str) - URL del producto (se ignora en el stub)
# Devuelve: bool - True si hay datos listos en `Data/analisis_productos.csv`, False en caso contrario
def ejecutar_proyecto_1(url):
    csv_path = os.path.join('Data', 'analisis_productos.csv')
    # Si ya existe el CSV de análisis, devolvemos True para que la UI pueda dibujar el reporte
    if os.path.exists(csv_path):
        return True
    # Si no existe, no intentamos scrapear aquí: devolvemos False (no destructivo)
    return False

class ZoroDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ZORO ANALYTICS PRO - FULL REPORT")
        self.geometry("1200x950")
        self.configure(fg_color="#0f111a")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color="#161b22")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="ZORO", font=("Impact", 40), text_color="#00d4ff").pack(pady=(40, 5))
        
        self.url_input = ctk.CTkEntry(self.sidebar, placeholder_text="Pegue link aquí...", height=40)
        self.url_input.pack(pady=20, padx=25, fill="x")
        
        self.btn = ctk.CTkButton(self.sidebar, text="INICIAR ANÁLISIS", command=self.iniciar,
                                 fg_color="#00d4ff", text_color="black", font=("Arial", 13, "bold"), height=45)
        self.btn.pack(pady=10, padx=25, fill="x")
        
        self.status = ctk.CTkLabel(self.sidebar, text="🟢 Sistema Online", text_color="#2ecc71")
        self.status.pack(side="bottom", pady=30)

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=0, column=1, sticky="nsew", padx=30, pady=20)

    def iniciar(self):
        url = self.url_input.get()
        if not url: return
        self.btn.configure(state="disabled", text="ESCANEANDO...")
        threading.Thread(target=self.proceso, args=(url,), daemon=True).start()
    def proceso(self, url):
        executor = _find_executor()
        if executor is None:
            self.after(0, lambda: self.btn.configure(state="normal", text="ERROR: EXECUTOR"))
            return

        try:
            if executor(url):
                self.after(0, self.dibujar)
            else:
                self.after(0, lambda: self.btn.configure(state="normal", text="ERROR"))
        except Exception:
            self.after(0, lambda: self.btn.configure(state="normal", text="ERROR"))

    def dibujar(self):
        df = pd.read_csv("Data/analisis_productos.csv")
        df['Sentimiento'] = df['Sentimiento'].str.upper()
        for w in self.scroll.winfo_children(): w.destroy()

        # --- CABECERA CON CONTADOR ---
        header = ctk.CTkFrame(self.scroll, fg_color="#161b22", corner_radius=15)
        header.pack(fill="x", pady=10)
        
        try:
            res = requests.get(df['Foto'].iloc[0], timeout=5)
            img = ctk.CTkImage(Image.open(BytesIO(res.content)), size=(150, 150))
            ctk.CTkLabel(header, image=img, text="").pack(side="left", padx=20, pady=20)
        except: pass

        info = ctk.CTkFrame(header, fg_color="transparent")
        info.pack(side="left", padx=20)
        ctk.CTkLabel(info, text=df['Producto'].iloc[0], font=("Arial", 16, "bold"), wraplength=400).pack(anchor="w")
        
        # EL CONTADOR QUE PEDISTE
        ctk.CTkLabel(info, text=f"BASE DE DATOS: {len(df)} RESEÑAS", font=("Arial", 30, "bold"), text_color="#00d4ff").pack(anchor="w")

        # Tomar 50 reseñas al azar y mostrar 3 ejemplos en la UI
        try:
            comentarios = df['Comentario'].dropna().astype(str)
            if len(comentarios) > 0:
                sample50 = comentarios.sample(n=min(50, len(comentarios)))
                muestras = sample50.sample(n=min(3, len(sample50))).tolist()
            else:
                muestras = []

            if muestras:
                sample_frame = ctk.CTkFrame(self.scroll, fg_color="#0f111a")
                sample_frame.pack(fill="x", pady=(5, 15), padx=10)
                ctk.CTkLabel(sample_frame, text="Ejemplos de reseñas:", font=("Arial", 12, "bold"), text_color="#00d4ff").pack(anchor="w", padx=10, pady=(8,4))
                for i, txt in enumerate(muestras, start=1):
                    short = txt if len(txt) <= 300 else txt[:297] + '...'
                    ctk.CTkLabel(sample_frame, text=f"{i}. {short}", font=("Arial", 11), wraplength=900, justify="left").pack(anchor="w", padx=12, pady=4)
        except Exception:
            pass

        # --- GRÁFICO CIRCULAR ---
        self.crear_pie(df)

        # --- GRÁFICOS DE BARRAS REESTABLECIDOS ---
        self.hacer_barras(df[df['Sentimiento'] == 'POSITIVO'], "PUNTOS A FAVOR", "#00ff94")
        self.hacer_barras(df[df['Sentimiento'] == 'NEGATIVO'], "PUNTOS CRÍTICOS", "#ff4b2b")

        self.btn.configure(state="normal", text="NUEVO ANÁLISIS")

    def crear_pie(self, df):
        cont = ctk.CTkFrame(self.scroll, fg_color="#161b22", corner_radius=15)
        cont.pack(fill="x", pady=15)
        counts = df['Sentimiento'].value_counts()
        colores = {'POSITIVO': '#00ff94', 'NEUTRAL': '#4a4a4a', 'NEGATIVO': '#ff4b2b'}
        
        fig, ax = plt.subplots(figsize=(6, 4))
        fig.patch.set_facecolor('#161b22')
        ax.pie(counts, labels=counts.index, autopct='%1.1f%%', colors=[colores.get(x) for x in counts.index], textprops={'color':"w"})
        plt.gca().add_artist(plt.Circle((0,0), 0.70, fc='#161b22')) # Efecto Donut
        
        canvas = FigureCanvasTkAgg(fig, master=cont)
        canvas.get_tk_widget().pack(pady=10)
        canvas.draw()

    def hacer_barras(self, sub_df, titulo, color):
        if sub_df.empty: return
        cont = ctk.CTkFrame(self.scroll, fg_color="#161b22", corner_radius=15)
        cont.pack(fill="x", pady=10)
        ctk.CTkLabel(cont, text=titulo, font=("Arial", 14, "bold"), text_color=color).pack(pady=5)
        
        counts = sub_df['Falla_Detectada'].value_counts()
        fig, ax = plt.subplots(figsize=(7, 3))
        fig.patch.set_facecolor('#161b22')
        ax.set_facecolor('#161b22')
        counts.plot(kind='barh', ax=ax, color=color)
        ax.tick_params(colors='white')
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=cont)
        canvas.get_tk_widget().pack(pady=10)
        canvas.draw()

if __name__ == "__main__":
    ZoroDashboard().mainloop()