import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary - Дневник погоды")
        self.root.geometry("900x650")
        
        # Файл для хранения данных
        self.data_file = "proekt.json"
        self.entries = []
        
        # Загрузка существующих данных
        self.load_data()
        
        # Создание интерфейса
        self.create_input_frame()
        self.create_filter_frame()
        self.create_entries_tree()
        self.create_button_frame()
        
        # Обновление отображения
        self.refresh_display()
    
    def create_input_frame(self):
        """Создание фрейма для ввода данных"""
        input_frame = ttk.LabelFrame(self.root, text="Добавить запись", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # Дата
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w", padx=5)
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.date_entry.grid(row=0, column=1, padx=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Температура
        ttk.Label(input_frame, text="Температура (°C):").grid(row=0, column=2, sticky="w", padx=5)
        self.temp_entry = ttk.Entry(input_frame, width=10)
        self.temp_entry.grid(row=0, column=3, padx=5)
        
        # Описание погоды
        ttk.Label(input_frame, text="Описание:").grid(row=0, column=4, sticky="w", padx=5)
        self.desc_entry = ttk.Entry(input_frame, width=25)
        self.desc_entry.grid(row=0, column=5, padx=5)
        
        # Осадки
        self.precipitation_var = tk.BooleanVar()
        ttk.Checkbutton(input_frame, text="Осадки", variable=self.precipitation_var).grid(row=0, column=6, padx=5)
        
        # Кнопка добавления
        ttk.Button(input_frame, text="Добавить запись", command=self.add_entry).grid(row=0, column=7, padx=10)
    
    def create_filter_frame(self):
        """Создание фрейма для фильтрации"""
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        # Фильтр по дате
        ttk.Label(filter_frame, text="Фильтр по дате:").grid(row=0, column=0, padx=5)
        self.filter_date_entry = ttk.Entry(filter_frame, width=15)
        self.filter_date_entry.grid(row=0, column=1, padx=5)
        
        # Фильтр по температуре
        ttk.Label(filter_frame, text="Температура выше (°C):").grid(row=0, column=2, padx=5)
        self.filter_temp_entry = ttk.Entry(filter_frame, width=10)
        self.filter_temp_entry.grid(row=0, column=3, padx=5)
        
        # Кнопки фильтрации
        ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).grid(row=0, column=4, padx=5)
        ttk.Button(filter_frame, text="Сбросить фильтр", command=self.reset_filter).grid(row=0, column=5, padx=5)
    
    def create_entries_tree(self):
        """Создание таблицы для отображения записей"""
        # Фрейм для таблицы и скролла
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Скроллбары
        scroll_y = ttk.Scrollbar(tree_frame, orient="vertical")
        scroll_x = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        # Таблица
        columns = ("date", "temperature", "description", "precipitation")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                  yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        # Настройка заголовков
        self.tree.heading("date", text="Дата")
        self.tree.heading("temperature", text="Температура (°C)")
        self.tree.heading("description", text="Описание")
        self.tree.heading("precipitation", text="Осадки")
        
        # Настройка ширины колонок
        self.tree.column("date", width=120)
        self.tree.column("temperature", width=120)
        self.tree.column("description", width=300)
        self.tree.column("precipitation", width=100)
        
        # Упаковка скроллбаров
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        
        # Настройка скролла
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
    
    def create_button_frame(self):
        """Создание фрейма с кнопками управления"""
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(button_frame, text="Сохранить в JSON", command=self.save_to_file).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Загрузить из JSON", command=self.load_from_file).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Удалить выбранное", command=self.delete_entry).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Очистить всё", command=self.clear_all).pack(side="left", padx=5)
    
    def validate_date(self, date_string):
        """Проверка корректности даты"""
        try:
            datetime.strptime(date_string, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def add_entry(self):
        """Добавление новой записи"""
        # Получение данных из полей ввода
        date = self.date_entry.get().strip()
        temp_str = self.temp_entry.get().strip()
        description = self.desc_entry.get().strip()
        precipitation = self.precipitation_var.get()
        
        # Валидация данных
        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return
        
        try:
            temperature = float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом!")
            return
        
        if not description:
            messagebox.showerror("Ошибка", "Описание не может быть пустым!")
            return
        
        # Добавление записи
        entry = {
            "date": date,
            "temperature": temperature,
            "description": description,
            "precipitation": "Да" if precipitation else "Нет"
        }
        
        self.entries.append(entry)
        self.save_to_file()
        self.refresh_display()
        
        # Очистка полей
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.precipitation_var.set(False)
        
        messagebox.showinfo("Успех", "Запись успешно добавлена!")
    
    def apply_filter(self):
        """Применение фильтров"""
        filter_date = self.filter_date_entry.get().strip()
        filter_temp = self.filter_temp_entry.get().strip()
        
        filtered_entries = self.entries.copy()
        
        # Фильтр по дате
        if filter_date:
            filtered_entries = [e for e in filtered_entries if e["date"] == filter_date]
        
        # Фильтр по температуре
        if filter_temp:
            try:
                temp_threshold = float(filter_temp)
                filtered_entries = [e for e in filtered_entries if e["temperature"] > temp_threshold]
            except ValueError:
                messagebox.showerror("Ошибка", "Температура для фильтра должна быть числом!")
                return
        
        self.display_entries(filtered_entries)
    
    def reset_filter(self):
        """Сброс фильтров"""
        self.filter_date_entry.delete(0, tk.END)
        self.filter_temp_entry.delete(0, tk.END)
        self.refresh_display()
    
    def display_entries(self, entries):
        """Отображение записей в таблице"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Добавление записей
        for entry in entries:
            self.tree.insert("", "end", values=(
                entry["date"],
                entry["temperature"],
                entry["description"],
                entry["precipitation"]
            ))
    
    def refresh_display(self):
        """Обновление отображения всех записей"""
        self.display_entries(self.entries)
    
    def delete_entry(self):
        """Удаление выбранной записи"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите запись для удаления!")
            return
        
        # Получение индекса выбранной записи
        for item in selected:
            values = self.tree.item(item)["values"]
            # Поиск и удаление записи
            for i, entry in enumerate(self.entries):
                if (entry["date"] == values[0] and 
                    entry["temperature"] == values[1] and 
                    entry["description"] == values[2]):
                    del self.entries[i]
                    break
        
        self.save_to_file()
        self.refresh_display()
        messagebox.showinfo("Успех", "Запись удалена!")
    
    def clear_all(self):
        """Очистка всех записей"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить ВСЕ записи?"):
            self.entries = []
            self.save_to_file()
            self.refresh_display()
            messagebox.showinfo("Успех", "Все записи удалены!")
    
    def save_to_file(self):
        """Сохранение записей в JSON файл"""
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {e}")
            return False
    
    def load_from_file(self):
        """Загрузка записей из JSON файла"""
        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                self.entries = json.load(f)
            self.refresh_display()
            messagebox.showinfo("Успех", "Данные успешно загружены!")
            return True
        except FileNotFoundError:
            messagebox.showwarning("Предупреждение", "Файл не найден!")
            return False
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {e}")
            return False
    
    def load_data(self):
        """Загрузка данных при запуске"""
        if os.path.exists(self.data_file):
            self.load_from_file()

def main():
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()

if __name__ == "__main__":
    main()