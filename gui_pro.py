import customtkinter as ctk
import pandas as pd
import os, threading, requests
from PIL import Image
from io import BytesIO
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import importlib

# Configuración de estilo global
ctk.set_appearance_mode("dark")

class ZoroDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ZORO ANALYTICS - PREMIUM EDITION")
        self.geometry("1200x900")
        self.configure(fg_color="#0f111a") # Fondo ultra oscuro

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar Estilizada ---
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color="#161b22")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="ZORO", font=("Orbitron", 35, "bold"), text_color="#00d4ff").pack(pady=(40, 5))
        ctk.CTkLabel(self.sidebar, text="DATA INTELLIGENCE", font=("Arial", 10, "bold"), text_color="gray").pack(pady=(0, 40))
        
        # Inputs con mejor estilo
        self.url_input = ctk.CTkEntry(self.sidebar, placeholder_text="Pegue el link del producto...", 
                                     height=40, border_color="#30363d", fg_color="#0d1117")
        self.url_input.pack(pady=10, padx=25, fill="x")
        
        self.btn = ctk.CTkButton(self.sidebar, text="EJECUTAR ANÁLISIS", command=self.iniciar,
                                 height=45, corner_radius=8, font=("Arial", 13, "bold"),
                                 fg_color="#00d4ff", text_color="black", hover_color="#00a3c7")
        self.btn.pack(pady=20, padx=25, fill="x")
        
        self.status = ctk.CTkLabel(self.sidebar, text="🟢 Sistema Online", font=("Arial", 11), text_color="#2ecc71")
        self.status.pack(side="bottom", pady=30)

        # --- Panel Principal ---
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=0, column=1, sticky="nsew", padx=30, pady=20)

    def iniciar(self):
        url = self.url_input.get()
        if not url: return
        self.btn.configure(state="disabled", text="ANALIZANDO...")
        self.status.configure(text="⏳ Extrayendo datos...", text_color="orange")
        threading.Thread(target=self.proceso, args=(url,), daemon=True).start()

    def proceso(self, url):
        # Buscar dinámicamente la implementación de `ejecutar_proyecto_1`
        executor = None
        candidates = ['scraper', 'runner', 'ejecutor', 'scraper_main', 'main', 'main_scraper']
        for mod in candidates:
            try:
                m = importlib.import_module(mod)
                func = getattr(m, 'ejecutar_proyecto_1', None)
                if callable(func):
                    executor = func
                    break
            except Exception:
                continue

        if executor is None:
            self.after(0, lambda: self.status.configure(text="❌ Función no encontrada", text_color="red"))
            self.after(0, lambda: self.btn.configure(state="normal", text="REINTENTAR"))
            return

        if executor(url):
            self.after(0, self.dibujar)
        else:
            self.after(0, lambda: self.status.configure(text="❌ Error en Red", text_color="red"))
            self.after(0, lambda: self.btn.configure(state="normal", text="REINTENTAR"))

    def dibujar(self):
        df = pd.read_csv("Data/analisis_productos.csv")
        df['Sentimiento'] = df['Sentimiento'].str.upper()
        for w in self.scroll.winfo_children(): w.destroy()

        # Cabecera tipo Tarjeta
        card_header = ctk.CTkFrame(self.scroll, fg_color="#161b22", corner_radius=15)
        card_header.pack(fill="x", pady=10)

        try:
            res = requests.get(df['Foto'].iloc[0], timeout=5)
            img = ctk.CTkImage(Image.open(BytesIO(res.content)), size=(180, 180))
            ctk.CTkLabel(card_header, image=img, text="").pack(side="left", padx=30, pady=20)
        except: pass
        
        info_txt = f"{df['Producto'].iloc[0]}\n\nTotal de opiniones: {len(df)}"
        ctk.CTkLabel(card_header, text=info_txt, font=("Arial", 20, "bold"), justify="left").pack(side="left", padx=10)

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

        # Contenedor de Gráficos
        self.hacer_grafico_bonito(df[df['Sentimiento'] == 'POSITIVO'], "PUNTOS A FAVOR", "#00ff94")
        self.hacer_grafico_bonito(df[df['Sentimiento'] == 'NEGATIVO'], "PUNTOS CRÍTICOS", "#ff4b2b")

        self.btn.configure(state="normal", text="NUEVO ANÁLISIS")
        self.status.configure(text="🟢 Reporte Generado", text_color="#2ecc71")

    def hacer_grafico_bonito(self, sub_df, titulo, color_primario):
        if sub_df.empty: return
        
        # Contenedor para el gráfico (Efecto Tarjeta)
        container = ctk.CTkFrame(self.scroll, fg_color="#161b22", corner_radius=15)
        container.pack(fill="x", pady=15, padx=5)
        
        ctk.CTkLabel(container, text=titulo, font=("Arial", 16, "bold"), text_color=color_primario).pack(pady=(15, 5))
        
        counts = sub_df['Falla_Detectada'].value_counts()
        
        # Configuración de Matplotlib Estético
        plt.rcParams['font.family'] = 'sans-serif'
        fig, ax = plt.subplots(figsize=(8, 4))
        fig.patch.set_facecolor('#161b22') # Match con el fondo de la tarjeta
        ax.set_facecolor('#161b22')
        
        # Dibujar barras
        bars = counts.plot(kind='barh', ax=ax, color=color_primario, width=0.7)
        
        # Limpiar bordes (Spines)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#30363d')
        ax.spines['bottom'].set_color('#30363d')
        
        # Etiquetas blancas y limpias
        ax.tick_params(colors='white', labelsize=10)
        ax.set_xlabel("Cantidad de menciones", color="gray", fontsize=9)
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=container)
        canvas.get_tk_widget().pack(pady=10, padx=20)
        canvas.draw()

if __name__ == "__main__":
    app = ZoroDashboard()
    app.mainloop()