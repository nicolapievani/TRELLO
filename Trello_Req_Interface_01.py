# 26/11/2025: Prima versione caricata

import Trello_Req_01 as Trello
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
from PIL import Image, ImageTk
import os

APP_NAME = "CUSTOM_TRELLO_CARDS"
APP_VERSION = "1.0.0"
APP_AUTHOR = "© 2025 Nicola Pievani. Tutti i diritti riservati."
APP_DESC = """IL SOFTWARE VIENE FORNITO "COSÌ COM’È", SENZA ALCUNA GARANZIA,
                ESPRESSA O IMPLICITA, INCLUSE MA NON LIMITATE ALLE GARANZIE DI
                COMMERCIABILITÀ O IDONEITÀ PER UNO SCOPO PARTICOLARE.
                IN NESSUN CASO L’AUTORE SARÀ RESPONSABILE PER DANNI DERIVANTI
                DALL’USO O DALL’IMPOSSIBILITÀ DI USARE IL SOFTWARE."""

# Cliccando sul logo appare la finestra delle info
def show_info():
    info = tk.Toplevel(root)
    info.title("Informazioni")
    info.resizable(False, False)
    info.overrideredirect(True)

    root_width = root.winfo_width()
    root_height = root.winfo_height()
    root_x = root.winfo_x()
    root_y = root.winfo_y()
    # Dimensioni della finestra info
    info_width = 420
    info_height = 300
    # Calcolo delle coordinate per centrare
    x = root_x + (root_width // 2) - (info_width // 2)
    y = root_y + (root_height // 2) - (info_height // 2)
    info.geometry(f"{info_width}x{info_height}+{x}+{y}")

    # Canvas per gradiente
    canvas = tk.Canvas(info, width=420, height=300, highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    steps = 300
    for i in range(steps):
        r, g = 0, 0
        b = int(255 - (255 * (i / steps)))  # da blu elettrico a nero
        color = f"#{r:02x}{g:02x}{b:02x}"
        canvas.create_line(0, i, 420, i, fill=color)

    # Titolo e info principali
    canvas.create_text(210, 40, text=APP_NAME, fill="white", font=("Segoe UI", 14, "bold"))
    canvas.create_text(210, 70, text=f"Versione: {APP_VERSION}", fill="white", font=("Segoe UI", 11))
    canvas.create_text(210, 90, text=f"Autore: {APP_AUTHOR}", fill="white", font=("Segoe UI", 11))

    # Frame per Text + Scrollbar
    frame = tk.Frame(info, bg="black")
    frame.place(x=10, y=120, width=400, height=120)

    text_box = tk.Text(frame,wrap="word",bg="black",fg="white",font=("Segoe UI", 10),relief="flat")
    text_box.insert("1.0", APP_DESC)
    text_box.config(state="disabled")  # rende il testo non modificabile
    text_box.pack(side="left", fill="both", expand=True)

    # Pulsante chiudi
    btn = tk.Button(info, text="Chiudi", command=info.destroy, relief="flat", bg="black", fg="white", activebackground="black")
    canvas.create_window(210, 260, window=btn)

def reset_data():
    # Entry normale
    titolo_entry.delete(0, "end")
    # Text multilinea
    descrizione_entry.delete("1.0", "end")
    # Reimposta la data al giorno corrente
    data_entry.set_date(datetime.date.today())

def inserisci():

    titolo = titolo_entry.get()
    descrizione = descrizione_entry.get("1.0", "end-1c")  # CORRETTO per Text
    categoria = categoria_combobox.get()
    priorita = priorita_combobox.get()
    macchina = macchina_combobox.get()
    data_selezionata = data_entry.get_date()
    data_formattata = data_selezionata.strftime('%Y-%m-%d')

    if titolo == "" or descrizione == "":
        messagebox.showinfo("ERRORE", "Inserire titolo e descrizione.")
        return
    
    limite = datetime.today().date() + timedelta(days=2)

    # Verifica che la data sia successiva di due giorni alla data corrente
    if data_selezionata < limite:
        messagebox.showinfo("ERRORE", "La data deve essere successiva alla data odierna di almeno 2 giorni.")
        return

    print(f"TITOLO: {titolo}")
    print(f"DESCRIZIONE: {descrizione}")
    print(f"CATEGORIA: {categoria}")
    print(f"PRIORITÀ: {priorita}")
    print(f"MACCHINA: {macchina}")
    print(f"DATA: {data_formattata}")

    if Trello.Inserisci(titolo, descrizione, categoria, priorita):
        reset_data()
        messagebox.showinfo("INFO", "L'inserimento è andato a buon fine.")
    else:
        messagebox.showinfo("INFO", "Impossibile caricare i dati in TRELLO.")

def start_move(event):
    root.x = event.x
    root.y = event.y

def do_move(event):
    deltax = event.x - root.x
    deltay = event.y - root.y
    new_x = root.winfo_x() + deltax
    new_y = root.winfo_y() + deltay
    root.geometry(f"+{new_x}+{new_y}")

# Creazione della finestra principale
root = tk.Tk()
root.overrideredirect(True)

#--------------------------------------
# Barra Header
header_frame = tk.Frame(root, bg="#264779", height=100)
header_frame.pack(side="top", fill="x")

file_logo = "Logo_QUARTECH.png"

if os.path.exists(file_logo):
    logo_image = Image.open(file_logo)
    logo_image = logo_image.resize((20, 20))
    logo = ImageTk.PhotoImage(logo_image)

    btn_info = tk.Button(header_frame, image=logo, compound="left",command=show_info, relief="flat", bd=2, highlightthickness=0, cursor="hand2")
    btn_info.pack(side="left", padx=4, pady=2)
else:
    btn_info = tk.Button(header_frame, text="???", compound="left",command=show_info, relief="flat", bd=2, highlightthickness=0, cursor="hand2")
    btn_info.pack(side="left", padx=4, pady=2)



title_label = tk.Label(header_frame, text="Inserimento BUG", fg="white", bg="#264779",font=("Arial", 12, "bold"))
title_label.pack(side="left", padx=2)

close_button = tk.Button(header_frame, text="X", command=root.destroy, bg="red", fg="white")
close_button.pack(side="right", padx=10, pady=10)

header_frame.bind("<ButtonPress-1>", start_move)
header_frame.bind("<B1-Motion>", do_move)
#--------------------------------------

# Main Frame
main_frame = tk.Frame(root, bg="#222244", highlightthickness=0)
main_frame.pack(fill="both", expand=True, padx=2, pady=2)

# Campo Titolo
tk.Label(main_frame, text="Titolo:", fg="white", bg=main_frame["bg"], font=("Arial", 12)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
titolo_entry = tk.Entry(main_frame, width=40)
titolo_entry.grid(row=0, column=1, padx=5, pady=5)

# Campo Descrizione
tk.Label(main_frame, text="Descrizione:", fg="white", bg=main_frame["bg"], font=("Arial", 12)).grid(row=1, column=0, padx=5, pady=5, sticky="e")
descrizione_entry = tk.Text(main_frame, width=40, height=5, wrap="word")
descrizione_entry.grid(row=1, column=1, padx=5, pady=5)

# Campo Data
tk.Label(main_frame, text="Data:", fg="white", bg=main_frame["bg"], font=("Arial", 12)).grid(row=2, column=0, padx=5, pady=5, sticky="e")
data_entry = DateEntry(main_frame, width=37, date_pattern='yyyy-mm-dd', mindate=datetime.today())
data_entry.grid(row=2, column=1, padx=5, pady=5)

# Combobox Categoria
tk.Label(main_frame, text="Categoria:", fg="white", bg=main_frame["bg"], font=("Arial", 12)).grid(row=3, column=0, padx=5, pady=5, sticky="e")
categoria_combobox = ttk.Combobox(main_frame, values=["BUGS", "MACHINES"], state="readonly")
categoria_combobox.grid(row=3, column=1, padx=5, pady=5)
categoria_combobox.current(0)

# Combobox Priorità
tk.Label(main_frame, text="Priorità:", fg="white", bg=main_frame["bg"], font=("Arial", 12)).grid(row=4, column=0, padx=5, pady=5, sticky="e")
priorita_combobox = ttk.Combobox(main_frame, values=["CRITICA", "ALTA", "MODERATA"], state="readonly")
priorita_combobox.grid(row=4, column=1, padx=5, pady=5)
priorita_combobox.current(0)

# Combobox Macchina
machines = [card['name'] for card in Trello.machine_cards]
tk.Label(main_frame, text="Macchina:", fg="white", bg=main_frame["bg"], font=("Arial", 12)).grid(row=5, column=0, padx=5, pady=5, sticky="e")
macchina_combobox = ttk.Combobox(main_frame, values=machines, state="readonly")
macchina_combobox.grid(row=5, column=1, padx=5, pady=5)
macchina_combobox.current(0)

# Pulsante Inserisci
inserisci_button = tk.Button(main_frame, text="V", bg="yellow", command=inserisci)
inserisci_button.grid(row=6, column=1, padx=5, pady=10, sticky="e")

root.mainloop()