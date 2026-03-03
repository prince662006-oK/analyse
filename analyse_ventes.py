import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def init_db():
    conn = sqlite3.connect('donnees.db')
    conn.execute('CREATE TABLE IF NOT EXISTS ventes (id INTEGER PRIMARY KEY, produit TEXT, montant REAL)')
    conn.commit()
    conn.close()

def ajouter_donnee(produit, montant):
    conn = sqlite3.connect('donnees.db')
    conn.execute('INSERT INTO ventes (produit, montant) VALUES (?, ?)', (produit, montant))
    conn.commit()
    conn.close()

def recuperer_stats():
    conn = sqlite3.connect('donnees.db')
    cursor = conn.cursor()
    cursor.execute('SELECT produit, SUM(montant) FROM ventes GROUP BY produit')
    data = cursor.fetchall()
    conn.close()
    return data

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Analyse de Données Pure Python")
        self.root.geometry("800x500")

        frame_saisie = ttk.LabelFrame(root, text=" Saisie des Ventes ", padding=20)
        frame_saisie.pack(side="left", fill="y", padx=20, pady=20)

        ttk.Label(frame_saisie, text="Produit:").pack(pady=5)
        self.entree_produit = ttk.Entry(frame_saisie)
        self.entree_produit.pack(pady=5)

        ttk.Label(frame_saisie, text="Montant (FCFA):").pack(pady=5)
        self.entree_montant = ttk.Entry(frame_saisie)
        self.entree_montant.pack(pady=5)

        ttk.Button(frame_saisie, text="Enregistrer & Analyser", command=self.valider).pack(pady=20)

        self.frame_graph = ttk.Frame(root)
        self.frame_graph.pack(side="right", expand=True, fill="both", padx=20, pady=20)
        
        self.tracer_graphique()

    def valider(self):
        prod = self.entree_produit.get()
        mont = self.entree_montant.get()
        if prod and mont:
            try:
                ajouter_donnee(prod, float(mont))
                self.tracer_graphique()
                self.entree_produit.delete(0, tk.END)
                self.entree_montant.delete(0, tk.END)
            except ValueError:
                messagebox.showerror("Erreur", "Le montant doit être un nombre !")
        else:
            messagebox.showwarning("Attention", "Remplissez tous les champs")

    def tracer_graphique(self):
        for widget in self.frame_graph.winfo_children():
            widget.destroy()

        stats = recuperer_stats()
        if not stats: return

        produits = [s[0] for s in stats]
        valeurs = [s[1] for s in stats]

        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        ax.pie(valeurs, labels=produits, autopct='%1.1f%%', startangle=140, colors=['#ff9999','#66b3ff','#99ff99'])
        ax.set_title("Répartition des Ventes")

        canvas = FigureCanvasTkAgg(fig, master=self.frame_graph)
        canvas.draw()
        canvas.get_tk_widget().pack()

if __name__ == "__main__":
    init_db()
    fenetre = tk.Tk()
    application = App(fenetre)
    fenetre.mainloop()