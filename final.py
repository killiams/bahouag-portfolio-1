import tkinter as tk
from tkinter import ttk, messagebox
from pymongo import MongoClient


class ScolariteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Scolarité Connect - Dashboard")
        self.root.geometry("900x700")

        # --- CONFIGURATION DES COULEURS (STYLE WEB) ---
        self.bg_color = "#f0f2f5"  # Gris très clair (fond)
        self.primary_color = "#1a73e8"  # Bleu Google (boutons/entêtes)
        self.accent_color = "#ffffff"  # Blanc (cadres)
        self.text_color = "#202124"  # Noir/Gris foncé (texte)
        self.danger_color = "#d93025"  # Rouge (réinitialisation)

        self.root.configure(bg=self.bg_color)

        # --- CONNEXION MONGODB ---
        try:
            self.client = MongoClient("mongodb://localhost:27017/")
            self.db = self.client["GestionScolaire"]
            self.students_col = self.db["Etudiants"]
            self.courses_col = self.db["Cours"]
            self.grades_col = self.db["Notes"]
        except Exception as e:
            messagebox.showerror("Erreur", f"Connexion MongoDB échouée: {e}")

        # --- CONFIGURATION DU STYLE TTK ---
        self.style = ttk.Style()
        self.style.theme_use('clam')  # Utilisation d'un thème de base flexible

        # Style des Onglets (Notebook)
        self.style.configure("TNotebook", background=self.bg_color, borderwidth=0)
        self.style.configure("TNotebook.Tab", background="#e8eaed", padding=[15, 5], font=('Segoe UI', 10))
        self.style.map("TNotebook.Tab", background=[("selected", self.primary_color)],
                       foreground=[("selected", "white")])

        # Style des Boutons
        self.style.configure("TButton", font=('Segoe UI', 10, 'bold'), borderwidth=0)
        self.style.configure("Primary.TButton", background=self.primary_color, foreground="white")
        self.style.map("Primary.TButton", background=[("active", "#1557b0")])

        # Style du Tableau (Treeview)
        self.style.configure("Treeview", font=('Segoe UI', 10), rowheight=30, background="white",
                             fieldbackground="white")
        self.style.configure("Treeview.Heading", font=('Segoe UI', 10, 'bold'), background="#e8eaed")

        # --- INTERFACE PRINCIPALE ---
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill="both", padx=20, pady=20)

        self.setup_student_tab()
        self.setup_course_tab()
        self.setup_grade_tab()
        self.setup_view_tab()

        # Pied de page (Footer)
        self.footer = tk.Frame(self.root, bg=self.bg_color)
        self.footer.pack(fill="x", side="bottom", padx=20, pady=10)

        self.btn_reset = tk.Button(self.footer, text="RÉINITIALISER TOUTES LES DONNÉES",
                                   bg=self.danger_color, fg="white", font=("Segoe UI", 9, "bold"),
                                   relief="flat", cursor="hand2", command=self.reset_database)
        self.btn_reset.pack(side="right")

    def setup_student_tab(self):
        tab = tk.Frame(self.notebook, bg=self.accent_color)
        self.notebook.add(tab, text="  👨‍🎓 Étudiants  ")

        container = tk.Frame(tab, bg=self.accent_color, padx=40, pady=40)
        container.pack(fill="both")

        tk.Label(container, text="Ajouter un nouvel étudiant", font=("Segoe UI", 16, "bold"),
                 bg=self.accent_color, fg=self.primary_color).pack(anchor="w", pady=(0, 20))

        # Champs de saisie stylisés
        self.ent_std_nom = self.create_input(container, "Nom complet")
        self.ent_std_age = self.create_input(container, "Âge")
        self.ent_std_filiere = self.create_input(container, "Filière académique")

        btn = ttk.Button(container, text="ENREGISTRER", style="Primary.TButton", command=self.add_student)
        btn.pack(pady=30, ipady=5, fill="x")

    def create_input(self, parent, label_text):
        frame = tk.Frame(parent, bg=self.accent_color)
        frame.pack(fill="x", pady=10)
        tk.Label(frame, text=label_text, font=("Segoe UI", 10), bg=self.accent_color, fg="#5f6368").pack(anchor="w")
        entry = tk.Entry(frame, font=("Segoe UI", 11), bg="#f8f9fa", relief="flat", highlightthickness=1,
                         highlightbackground="#dadce0")
        entry.pack(fill="x", ipady=8, pady=5)
        return entry

    def setup_course_tab(self):
        tab = tk.Frame(self.notebook, bg=self.accent_color)
        self.notebook.add(tab, text="  📚 Cours  ")
        container = tk.Frame(tab, bg=self.accent_color, padx=40, pady=40)
        container.pack(fill="both")

        tk.Label(container, text="Gestion des modules", font=("Segoe UI", 16, "bold"), bg=self.accent_color,
                 fg=self.primary_color).pack(anchor="w", pady=(0, 20))
        self.ent_course_name = self.create_input(container, "Nom du cours")
        ttk.Button(container, text="AJOUTER LE MODULE", style="Primary.TButton", command=self.add_course).pack(pady=20,
                                                                                                               fill="x",
                                                                                                               ipady=5)

    def setup_grade_tab(self):
        tab = tk.Frame(self.notebook, bg=self.accent_color)
        self.notebook.add(tab, text="  ⚖️ Notes  ")
        container = tk.Frame(tab, bg=self.accent_color, padx=40, pady=40)
        container.pack(fill="both")

        tk.Label(container, text="Saisie des évaluations", font=("Segoe UI", 16, "bold"), bg=self.accent_color,
                 fg=self.primary_color).pack(anchor="w", pady=(0, 20))
        self.ent_grade_std = self.create_input(container, "Nom de l'étudiant")
        self.ent_grade_course = self.create_input(container, "Cours")
        self.ent_grade_val = self.create_input(container, "Note (sur 20)")

        ttk.Button(container, text="VALIDER LA NOTE", style="Primary.TButton", command=self.add_grade).pack(pady=20,
                                                                                                            fill="x",
                                                                                                            ipady=5)

    def setup_view_tab(self):
        tab = tk.Frame(self.notebook, bg=self.accent_color)
        self.notebook.add(tab, text="  👁️ Liste Globale  ")

        # Frame pour le tableau
        table_frame = tk.Frame(tab, bg=self.accent_color, padx=20, pady=20)
        table_frame.pack(expand=True, fill="both")

        cols = ('Nom', 'Âge', 'Filière')
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings', selectmode="browse")

        for col in cols:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, anchor="center")

        self.tree.pack(expand=True, fill="both")

        btn_frame = tk.Frame(tab, bg=self.accent_color)
        btn_frame.pack(fill="x", pady=10)
        ttk.Button(btn_frame, text="RAFRAÎCHIR LES DONNÉES", command=self.refresh_table).pack()

        self.refresh_table()

    # --- LOGIQUE ---
    def add_student(self):
        nom, age, filiere = self.ent_std_nom.get(), self.ent_std_age.get(), self.ent_std_filiere.get()
        if nom and age and filiere:
            self.students_col.insert_one({"nom": nom, "age": age, "filiere": filiere})
            messagebox.showinfo("Succès", "Données enregistrées dans MongoDB")
            self.refresh_table()
            self.clear_fields([self.ent_std_nom, self.ent_std_age, self.ent_std_filiere])

    def add_course(self):
        if self.ent_course_name.get():
            self.courses_col.insert_one({"libelle": self.ent_course_name.get()})
            messagebox.showinfo("Succès", "Cours ajouté")
            self.ent_course_name.delete(0, tk.END)

    def add_grade(self):
        if self.ent_grade_std.get() and self.ent_grade_val.get():
            self.grades_col.insert_one({
                "etudiant": self.ent_grade_std.get(),
                "cours": self.ent_grade_course.get(),
                "note": self.ent_grade_val.get()
            })
            messagebox.showinfo("Succès", "Note enregistrée")

    def refresh_table(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for student in self.students_col.find():
            self.tree.insert('', 'end', values=(student['nom'], student['age'], student['filiere']))

    def reset_database(self):
        if messagebox.askyesno("Attention", "Voulez-vous vider toute la base de données ?"):
            self.students_col.delete_many({})
            self.courses_col.delete_many({})
            self.grades_col.delete_many({})
            self.refresh_table()

    def clear_fields(self, fields):
        for f in fields: f.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = ScolariteApp(root)
    root.mainloop()