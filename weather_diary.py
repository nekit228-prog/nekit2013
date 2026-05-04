import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary - Дневник погоды")
        self.root.geometry("800x600")
        
        self.entries = []
        self.filename = "weather_diary.json"
        
        self.load_from_file()
        self.create_widgets()
        self.update_list()
        
    def create_widgets(self):
        # Frame для ввода данных
        input_frame = ttk.LabelFrame(self.root, text="Добавить запись", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # Поле Дата
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Поле Температура
        ttk.Label(input_frame, text="Температура (°C):").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.temp_entry = ttk.Entry(input_frame, width=10)
        self.temp_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # Поле Описание
        ttk.Label(input_frame, text="Описание:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.desc_entry = ttk.Entry(input_frame, width=40)
        self.desc_entry.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky="ew")
        
        # Чекбокс Осадки
        self.precipitation_var = tk.BooleanVar()
        ttk.Checkbutton(input_frame, text="Осадки", variable=self.precipitation_var).grid(row=2, column=0, padx=5, pady=5)
        
        # Кнопка Добавить
        ttk.Button(input_frame, text="Добавить запись", command=self.add_entry).grid(row=2, column=1, padx=5, pady=5)
        
        # Frame для фильтрации
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        # Фильтр по дате
        ttk.Label(filter_frame, text="Фильтр по дате:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_date_entry = ttk.Entry(filter_frame, width=15)
        self.filter_date_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(filter_frame, text="Применить", command=self.apply_date_filter).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_date_filter).grid(row=0, column=3, padx=5, pady=5)
        
        # Фильтр по температуре
        ttk.Label(filter_frame, text="Фильтр по температуре (>):").grid(row=1, column=0, padx=5, pady=5)
        self.filter_temp_entry = ttk.Entry(filter_frame, width=10)
        self.filter_temp_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(filter_frame, text="Применить", command=self.apply_temp_filter).grid(row=1, column=2, padx=5, pady=5)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_temp_filter).grid(row=1, column=3, padx=5, pady=5)
        
        # Кнопки сохранения/загрузки
        buttons_frame = ttk.Frame(self.root)
        buttons_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(buttons_frame, text="Сохранить в JSON", command=self.save_to_file).pack(side="left", padx=5)
        ttk.Button(buttons_frame, text="Загрузить из JSON", command=self.load_from_file).pack(side="left", padx=5)
        ttk.Button(buttons_frame, text="Показать все записи", command=self.show_all).pack(side="left", padx=5)
        
        # Таблица для отображения записей
        columns = ("date", "temperature", "description", "precipitation")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)
        
        self.tree.heading("date", text="Дата")
        self.tree.heading("temperature", text="Температура (°C)")
        self.tree.heading("description", text="Описание")
        self.tree.heading("precipitation", text="Осадки")
        
        self.tree.column("date", width=100)
        self.tree.column("temperature", width=100)
        self.tree.column("description", width=300)
        self.tree.column("precipitation", width=80)
        
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        scrollbar.pack(side="right", fill="y", pady=5)
        
    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def validate_temperature(self, temp_str):
        try:
            float(temp_str)
            return True
        except ValueError:
            return False
    
    def add_entry(self):
        date = self.date_entry.get().strip()
        temperature = self.temp_entry.get().strip()
        description = self.desc_entry.get().strip()
        precipitation = self.precipitation_var.get()
        
        # Валидация
        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
            return
        
        if not self.validate_temperature(temperature):
            messagebox.showerror("Ошибка", "Температура должна быть числом")
            return
        
        if not description:
            messagebox.showerror("Ошибка", "Описание не может быть пустым")
            return
        
        entry = {
            "date": date,
            "temperature": float(temperature),
            "description": description,
            "precipitation": "Да" if precipitation else "Нет"
        }
        
        self.entries.append(entry)
        self.update_list()
        
        # Очистка полей
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.precipitation_var.set(False)
        
        messagebox.showinfo("Успех", "Запись добавлена")
    
    def update_list(self, entries_to_show=None):
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if entries_to_show is None:
            entries_to_show = self.entries
        
        # Сортировка по дате
        entries_to_show.sort(key=lambda x: x["date"])
        
        for entry in entries_to_show:
            self.tree.insert("", "end", values=(
                entry["date"],
                entry["temperature"],
                entry["description"],
                entry["precipitation"]
            ))
    
    def apply_date_filter(self):
        filter_date = self.filter_date_entry.get().strip()
        
        if not filter_date:
            messagebox.showwarning("Предупреждение", "Введите дату для фильтрации")
            return
        
        if not self.validate_date(filter_date):
            messagebox.showerror("Ошибка", "Неверный формат даты")
            return
        
        filtered = [e for e in self.entries if e["date"] == filter_date]
        
        if not filtered:
            messagebox.showinfo("Информация", f"Записей за {filter_date} не найдено")
        
        self.update_list(filtered)
    
    def reset_date_filter(self):
        self.filter_date_entry.delete(0, tk.END)
        self.update_list()
    
    def apply_temp_filter(self):
        filter_temp = self.filter_temp_entry.get().strip()
        
        if not filter_temp:
            messagebox.showwarning("Предупреждение", "Введите значение температуры")
            return
        
        if not self.validate_temperature(filter_temp):
            messagebox.showerror("Ошибка", "Температура должна быть числом")
            return
        
        temp_threshold = float(filter_temp)
        filtered = [e for e in self.entries if e["temperature"] > temp_threshold]
        
        if not filtered:
            messagebox.showinfo("Информация", f"Записей с температурой выше {temp_threshold}°C не найдено")
        
        self.update_list(filtered)
    
    def reset_temp_filter(self):
        self.filter_temp_entry.delete(0, tk.END)
        self.update_list()
    
    def save_to_file(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Успех", f"Данные сохранены в {self.filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {e}")
    
    def load_from_file(self):
        if not os.path.exists(self.filename):
            messagebox.showwarning("Предупреждение", f"Файл {self.filename} не найден")
            return
        
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                self.entries = json.load(f)
            self.update_list()
            messagebox.showinfo("Успех", f"Данные загружены из {self.filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {e}")
    
    def show_all(self):
        self.filter_date_entry.delete(0, tk.END)
        self.filter_temp_entry.delete(0, tk.END)
        self.update_list()

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()