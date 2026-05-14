import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class MovieApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library | Личная кинотека")
        self.root.geometry("850x550")
        self.movies = []
        self.file_name = "movies.json"

        self._create_widgets()
        self.load_movies()

    def _create_widgets(self):
        # === Форма ввода ===
        frm_form = ttk.Frame(self.root, padding=15)
        frm_form.pack(fill="x")

        ttk.Label(frm_form, text="Название:").grid(row=0, column=0, sticky="w")
        self.entry_title = ttk.Entry(frm_form, width=30)
        self.entry_title.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frm_form, text="Жанр:").grid(row=0, column=2, sticky="w")
        self.entry_genre = ttk.Entry(frm_form, width=15)
        self.entry_genre.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(frm_form, text="Год выпуска:").grid(row=1, column=0, sticky="w")
        self.entry_year = ttk.Entry(frm_form, width=10)
        self.entry_year.grid(row=1, column=1, sticky="w", padx=5, pady=5)

        ttk.Label(frm_form, text="Рейтинг (0-10):").grid(row=1, column=2, sticky="w")
        self.entry_rating = ttk.Entry(frm_form, width=10)
        self.entry_rating.grid(row=1, column=3, sticky="w", padx=5, pady=5)

        self.btn_add = ttk.Button(frm_form, text="Добавить фильм", command=self.add_movie)
        self.btn_add.grid(row=2, column=1, columnspan=2, pady=10, sticky="ew")

        # === Панель фильтров ===
        frm_filter = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        frm_filter.pack(fill="x", pady=10, padx=15)

        ttk.Label(frm_filter, text="Жанр:").pack(side="left", padx=(0, 5))
        self.filter_genre = ttk.Entry(frm_filter, width=15)
        self.filter_genre.pack(side="left", padx=5)

        ttk.Label(frm_filter, text="Год:").pack(side="left", padx=(15, 5))
        self.filter_year = ttk.Entry(frm_filter, width=10)
        self.filter_year.pack(side="left", padx=5)

        self.btn_filter = ttk.Button(frm_filter, text="Применить", command=self.apply_filter)
        self.btn_filter.pack(side="left", padx=10)

        self.btn_clear = ttk.Button(frm_filter, text="Сбросить", command=self.reset_filter)
        self.btn_clear.pack(side="left", padx=5)

        # === Таблица ===
        frm_table = ttk.Frame(self.root, padding=10)
        frm_table.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(frm_table, columns=("title", "genre", "year", "rating"), show="headings")
        self.tree.heading("title", text="Название")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("year", text="Год")
        self.tree.heading("rating", text="Рейтинг")

        self.tree.column("title", width=250)
        self.tree.column("genre", width=120)
        self.tree.column("year", width=70, anchor="center")
        self.tree.column("rating", width=70, anchor="center")

        scroll = ttk.Scrollbar(frm_table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # === Кнопки сохранения/загрузки ===
        frm_io = ttk.Frame(self.root, padding=10)
        frm_io.pack(fill="x")
        ttk.Button(frm_io, text="Сохранить в JSON", command=self.save_movies).pack(side="left", padx=5)
        ttk.Button(frm_io, text="Загрузить из JSON", command=self.load_movies).pack(side="left", padx=5)

    # --- Валидация ---
    def validate_input(self):
        title = self.entry_title.get().strip()
        genre = self.entry_genre.get().strip()
        year_str = self.entry_year.get().strip()
        rating_str = self.entry_rating.get().strip()

        if not title or not genre:
            messagebox.showerror("Ошибка ввода", "Поля 'Название' и 'Жанр' обязательны.")
            return None

        try:
            year = int(year_str)
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Год должен быть целым числом.")
            return None

        try:
            rating = float(rating_str)
            if not (0 <= rating <= 10):
                messagebox.showerror("Ошибка ввода", "Рейтинг должен быть в диапазоне от 0 до 10.")
                return None
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Рейтинг должен быть числом.")
            return None

        return {"title": title, "genre": genre, "year": year, "rating": rating}

    # --- Основные функции ---
    def add_movie(self):
        movie = self.validate_input()
        if movie:
            self.movies.append(movie)
            self.refresh_table(self.movies)
            self._clear_form()
            messagebox.showinfo("Успех", "Фильм успешно добавлен!")

    def refresh_table(self, movies_list):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for m in movies_list:
            self.tree.insert("", tk.END, values=(m["title"], m["genre"], m["year"], m["rating"]))

    def apply_filter(self):
        genre = self.filter_genre.get().strip().lower()
        year_str = self.filter_year.get().strip()

        filtered = []
        for m in self.movies:
            match_genre = genre == "" or genre in m["genre"].lower()
            match_year = True
            if year_str:
                try:
                    match_year = int(year_str) == m["year"]
                except ValueError:
                    match_year = False
            if match_genre and match_year:
                filtered.append(m)

        self.refresh_table(filtered)

    def reset_filter(self):
        self.filter_genre.delete(0, tk.END)
        self.filter_year.delete(0, tk.END)
        self.refresh_table(self.movies)

    def save_movies(self):
        with open(self.file_name, "w", encoding="utf-8") as f:
            json.dump(self.movies, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Сохранение", f"Данные сохранены в {self.file_name}")

    def load_movies(self):
        if os.path.exists(self.file_name):
            try:
                with open(self.file_name, "r", encoding="utf-8") as f:
                    self.movies = json.load(f)
            except json.JSONDecodeError:
                self.movies = []
        else:
            self.movies = []
        self.refresh_table(self.movies)

    def _clear_form(self):
        self.entry_title.delete(0, tk.END)
        self.entry_genre.delete(0, tk.END)
        self.entry_year.delete(0, tk.END)
        self.entry_rating.delete(0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieApp(root)
    root.mainloop()
