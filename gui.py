"""
Модуль графического интерфейса на основе Tkinter.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import seaborn as sns

from models import Client, Product, Order, OrderItem, Validator
from db import Database
from analysis import DataAnalyzer


class MainApplication:
    """Главное окно приложения."""

    def __init__(self, root: tk.Tk, db: Database):
        """
        Инициализация главного окна.

        Parameters
        ----------
        root : tk.Tk
            Корневое окно Tkinter.
        db : Database
            Объект базы данных.
        """
        self.root = root
        self.db = db
        self.analyzer = DataAnalyzer(db)

        # Текущие данные
        self.current_clients = []
        self.current_products = []
        self.current_orders = []

        # Создание интерфейса
        self.setup_ui()

        # Загрузка начальных данных
        self.load_initial_data()

    def setup_ui(self):
        """Настройка пользовательского интерфейса."""
        # Настройка стилей
        self.setup_styles()

        # Создание верхнего меню
        self.create_menu()

        # Создание основного фрейма с вкладками
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Создание вкладок
        self.create_clients_tab()
        self.create_products_tab()
        self.create_orders_tab()
        self.create_analysis_tab()
        self.create_import_export_tab()

    def setup_styles(self):
        """Настройка стилей виджетов."""
        style = ttk.Style()
        style.theme_use('clam')

        # Настройка цветов
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 11, 'bold'))
        style.configure('Success.TButton', foreground='green')
        style.configure('Danger.TButton', foreground='red')

    def create_menu(self):
        """Создание верхнего меню."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Меню "Файл"
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Создать резервную копию", command=self.backup_database)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)

        # Меню "Справка"
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Справка", menu=help_menu)
        help_menu.add_command(label="О программе", command=self.show_about)

    def create_clients_tab(self):
        """Создание вкладки для работы с клиентами."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Клиенты")

        # Панель управления
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(control_frame, text="Добавить клиента",
                   command=self.add_client_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Редактировать",
                   command=self.edit_client_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Удалить",
                   command=self.delete_client).pack(side=tk.LEFT, padx=2)

        # Поле поиска
        search_frame = ttk.Frame(control_frame)
        search_frame.pack(side=tk.RIGHT, padx=5)

        ttk.Label(search_frame, text="Поиск:").pack(side=tk.LEFT)
        self.client_search_var = tk.StringVar()
        self.client_search_var.trace('w', lambda *args: self.search_clients())
        search_entry = ttk.Entry(search_frame, textvariable=self.client_search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=2)

        # Таблица клиентов
        columns = ("ID", "ФИО", "Email", "Телефон", "Город", "Дата регистрации")
        self.clients_tree = ttk.Treeview(tab, columns=columns, show='headings', height=15)

        # Настройка колонок
        for col in columns:
            self.clients_tree.heading(col, text=col)
            self.clients_tree.column(col, width=100)

        # Полосы прокрутки
        scrollbar = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.clients_tree.yview)
        self.clients_tree.configure(yscrollcommand=scrollbar.set)

        # Размещение виджетов
        self.clients_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0), pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 5), pady=5)

        # Привязка событий
        self.clients_tree.bind('<Double-Button-1>', lambda e: self.edit_client_dialog())

    def create_products_tab(self):
        """Создание вкладки для работы с товарами."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Товары")

        # Панель управления
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(control_frame, text="Добавить товар",
                   command=self.add_product_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Редактировать",
                   command=self.edit_product_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Удалить",
                   command=self.delete_product).pack(side=tk.LEFT, padx=2)

        # Поле поиска
        search_frame = ttk.Frame(control_frame)
        search_frame.pack(side=tk.RIGHT, padx=5)

        ttk.Label(search_frame, text="Категория:").pack(side=tk.LEFT)
        self.category_var = tk.StringVar()
        self.category_var.set("Все")
        categories = ["Все", "Электроника", "Одежда", "Книги", "Продукты", "Другое"]
        category_combo = ttk.Combobox(search_frame, textvariable=self.category_var,
                                      values=categories, state="readonly", width=15)
        category_combo.pack(side=tk.LEFT, padx=2)
        category_combo.bind('<<ComboboxSelected>>', lambda e: self.filter_products())

        # Таблица товаров
        columns = ("ID", "Название", "Цена", "Категория", "Описание")
        self.products_tree = ttk.Treeview(tab, columns=columns, show='headings', height=15)

        # Настройка колонок
        for col in columns:
            self.products_tree.heading(col, text=col)
            self.products_tree.column(col, width=100)

        # Полосы прокрутки
        scrollbar = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=scrollbar.set)

        # Размещение виджетов
        self.products_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0), pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 5), pady=5)

    def create_orders_tab(self):
        """Создание вкладки для работы с заказами."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Заказы")

        # Панель управления
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(control_frame, text="Создать заказ",
                   command=self.create_order_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Изменить статус",
                   command=self.change_order_status_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Удалить",
                   command=self.delete_order).pack(side=tk.LEFT, padx=2)

        # Фильтры
        filter_frame = ttk.Frame(control_frame)
        filter_frame.pack(side=tk.RIGHT, padx=5)

        # Фильтр по дате
        ttk.Label(filter_frame, text="С:").pack(side=tk.LEFT)
        self.start_date_var = tk.StringVar(value=(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        start_entry = ttk.Entry(filter_frame, textvariable=self.start_date_var, width=12)
        start_entry.pack(side=tk.LEFT, padx=2)

        ttk.Label(filter_frame, text="По:").pack(side=tk.LEFT)
        self.end_date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        end_entry = ttk.Entry(filter_frame, textvariable=self.end_date_var, width=12)
        end_entry.pack(side=tk.LEFT, padx=2)

        ttk.Button(filter_frame, text="Применить",
                   command=self.filter_orders_by_date).pack(side=tk.LEFT, padx=2)

        # Таблица заказов
        columns = ("ID", "Клиент", "Дата", "Статус", "Сумма", "Товары")
        self.orders_tree = ttk.Treeview(tab, columns=columns, show='headings', height=15)

        # Настройка колонок
        for col in columns:
            self.orders_tree.heading(col, text=col)
            self.orders_tree.column(col, width=100)

        # Полосы прокрутки
        scrollbar = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.orders_tree.yview)
        self.orders_tree.configure(yscrollcommand=scrollbar.set)

        # Размещение виджетов
        self.orders_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0), pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 5), pady=5)

        # Привязка событий
        self.orders_tree.bind('<Double-Button-1>', lambda e: self.show_order_details())

    def create_analysis_tab(self):
        """Создание вкладки для анализа данных."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Аналитика")

        # Панель управления
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill=tk.X, padx=5, pady=5)

        # Выбор типа анализа
        analysis_types = [
            "Динамика продаж",
            "Топ товаров",
            "Топ клиентов",
            "Распределение по категориям",
            "Граф связей клиентов"
        ]

        self.analysis_var = tk.StringVar(value=analysis_types[0])
        analysis_combo = ttk.Combobox(control_frame, textvariable=self.analysis_var,
                                      values=analysis_types, state="readonly", width=20)
        analysis_combo.pack(side=tk.LEFT, padx=2)

        # Выбор периода
        period_frame = ttk.Frame(control_frame)
        period_frame.pack(side=tk.LEFT, padx=10)

        ttk.Label(period_frame, text="Период:").pack(side=tk.LEFT)
        self.period_var = tk.StringVar(value="30 дней")
        periods = ["7 дней", "30 дней", "90 дней", "Год", "Все время"]
        period_combo = ttk.Combobox(period_frame, textvariable=self.period_var,
                                    values=periods, state="readonly", width=10)
        period_combo.pack(side=tk.LEFT, padx=2)

        # Кнопка обновления
        ttk.Button(control_frame, text="Обновить график",
                   command=self.update_analysis).pack(side=tk.LEFT, padx=2)

        # Область для графиков
        self.analysis_frame = ttk.Frame(tab)
        self.analysis_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Статистика
        stats_frame = ttk.LabelFrame(tab, text="Статистика", padding=10)
        stats_frame.pack(fill=tk.X, padx=5, pady=5)

        self.stats_label = ttk.Label(stats_frame, text="")
        self.stats_label.pack()

    def create_import_export_tab(self):
        """Создание вкладки для импорта/экспорта данных."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Импорт/Экспорт")

        # Экспорт
        export_frame = ttk.LabelFrame(tab, text="Экспорт данных", padding=10)
        export_frame.pack(fill=tk.X, padx=10, pady=5)

        # Выбор типа данных
        ttk.Label(export_frame, text="Тип данных:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.export_type_var = tk.StringVar(value="clients")
        export_types = [("Клиенты", "clients"), ("Товары", "products"), ("Заказы", "orders")]

        for i, (text, value) in enumerate(export_types):
            rb = ttk.Radiobutton(export_frame, text=text, variable=self.export_type_var, value=value)
            rb.grid(row=0, column=i + 1, padx=5, pady=5)

        # Выбор формата
        ttk.Label(export_frame, text="Формат:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.export_format_var = tk.StringVar(value="csv")

        csv_rb = ttk.Radiobutton(export_frame, text="CSV", variable=self.export_format_var, value="csv")
        csv_rb.grid(row=1, column=1, padx=5, pady=5)

        json_rb = ttk.Radiobutton(export_frame, text="JSON", variable=self.export_format_var, value="json")
        json_rb.grid(row=1, column=2, padx=5, pady=5)

        # Кнопка экспорта
        ttk.Button(export_frame, text="Экспортировать...",
                   command=self.export_data).grid(row=1, column=3, padx=10, pady=5)

        # Импорт
        import_frame = ttk.LabelFrame(tab, text="Импорт данных", padding=10)
        import_frame.pack(fill=tk.X, padx=10, pady=5)

        # Выбор типа данных для импорта
        ttk.Label(import_frame, text="Тип данных:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.import_type_var = tk.StringVar(value="clients")
        import_types = [("Клиенты", "clients"), ("Товары", "products")]

        for i, (text, value) in enumerate(import_types):
            rb = ttk.Radiobutton(import_frame, text=text, variable=self.import_type_var, value=value)
            rb.grid(row=0, column=i + 1, padx=5, pady=5)

        # Выбор формата
        ttk.Label(import_frame, text="Формат:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.import_format_var = tk.StringVar(value="csv")

        csv_rb = ttk.Radiobutton(import_frame, text="CSV", variable=self.import_format_var, value="csv")
        csv_rb.grid(row=1, column=1, padx=5, pady=5)

        json_rb = ttk.Radiobutton(import_frame, text="JSON", variable=self.import_format_var, value="json")
        json_rb.grid(row=1, column=2, padx=5, pady=5)

        # Кнопка импорта
        ttk.Button(import_frame, text="Импортировать...",
                   command=self.import_data).grid(row=1, column=3, padx=10, pady=5)

        # Информационная панель
        info_frame = ttk.LabelFrame(tab, text="Информация", padding=10)
        info_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.info_text = tk.Text(info_frame, height=10, width=50)
        scrollbar = ttk.Scrollbar(info_frame, orient=tk.VERTICAL, command=self.info_text.yview)
        self.info_text.configure(yscrollcommand=scrollbar.set)

        self.info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Заполнение информационной панели
        self.update_info_panel()

    def load_initial_data(self):
        """Загрузка начальных данных."""
        try:
            self.load_clients()
            self.load_products()
            self.load_orders()
            self.update_analysis()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {str(e)}")

    def load_clients(self):
        """Загрузка клиентов в таблицу."""
        # Очистка таблицы
        for item in self.clients_tree.get_children():
            self.clients_tree.delete(item)

        # Загрузка данных
        self.current_clients = self.db.get_all_clients()

        # Заполнение таблицы
        for client in self.current_clients:
            self.clients_tree.insert('', tk.END, values=(
                client.id,
                client.full_name,
                client.email,
                client.phone,
                client.city,
                client.registration_date
            ))

    def load_products(self):
        """Загрузка товаров в таблицу."""
        # Очистка таблицы
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)

        # Загрузка данных
        self.current_products = self.db.get_all_products()

        # Заполнение таблицы
        for product in self.current_products:
            self.products_tree.insert('', tk.END, values=(
                product.id,
                product.name,
                f"{product.price:.2f} руб.",
                product.category,
                product.description[:50] + "..." if len(product.description) > 50 else product.description
            ))

    def load_orders(self):
        """Загрузка заказов в таблицу."""
        # Очистка таблицы
        for item in self.orders_tree.get_children():
            self.orders_tree.delete(item)

        # Загрузка данных
        self.current_orders = self.db.get_all_orders()

        # Заполнение таблицы
        for order in self.current_orders:
            client = self.db.get_client(order.client_id)
            client_name = client.full_name if client else f"Клиент #{order.client_id}"

            self.orders_tree.insert('', tk.END, values=(
                order.id,
                client_name,
                order.order_date,
                order.status,
                f"{order.total_amount:.2f} руб.",
                order.item_count
            ))

    def search_clients(self):
        """Поиск клиентов."""
        search_term = self.client_search_var.get().strip()

        # Очистка таблицы
        for item in self.clients_tree.get_children():
            self.clients_tree.delete(item)

        if search_term:
            # Поиск клиентов
            clients = self.db.search_clients(search_term)
        else:
            # Загрузка всех клиентов
            clients = self.db.get_all_clients()

        # Заполнение таблицы
        for client in clients:
            self.clients_tree.insert('', tk.END, values=(
                client.id,
                client.full_name,
                client.email,
                client.phone,
                client.city,
                client.registration_date
            ))

    def filter_products(self):
        """Фильтрация товаров по категории."""
        category = self.category_var.get()

        # Очистка таблицы
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)

        if category == "Все":
            products = self.db.get_all_products()
        else:
            products = self.db.get_products_by_category(category)

        # Заполнение таблицы
        for product in products:
            self.products_tree.insert('', tk.END, values=(
                product.id,
                product.name,
                f"{product.price:.2f} руб.",
                product.category,
                product.description[:50] + "..." if len(product.description) > 50 else product.description
            ))

    def filter_orders_by_date(self):
        """Фильтрация заказов по дате."""
        start_date = self.start_date_var.get()
        end_date = self.end_date_var.get()

        # Валидация дат
        if not Validator.validate_date(start_date):
            messagebox.showerror("Ошибка", "Некорректная начальная дата")
            return

        if not Validator.validate_date(end_date):
            messagebox.showerror("Ошибка", "Некорректная конечная дата")
            return

        # В реальном приложении здесь был бы запрос к БД с фильтрацией по дате
        # Для упрощения просто показываем все заказы
        self.load_orders()

    def add_client_dialog(self):
        """Диалог добавления нового клиента."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить клиента")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        # Поля формы
        fields = [
            ("ФИО", "full_name"),
            ("Email", "email"),
            ("Телефон", "phone"),
            ("Адрес", "address"),
            ("Город", "city")
        ]

        entries = {}

        for i, (label, key) in enumerate(fields):
            ttk.Label(dialog, text=label + ":").grid(row=i, column=0, sticky=tk.W, padx=10, pady=5)
            entry = ttk.Entry(dialog, width=30)
            entry.grid(row=i, column=1, padx=10, pady=5, sticky=tk.EW)
            entries[key] = entry

        # Кнопки
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)

        def save_client():
            try:
                # Сбор данных из полей
                data = {}
                for key, entry in entries.items():
                    value = entry.get().strip()
                    if not value and key in ['full_name', 'email', 'phone']:
                        messagebox.showerror("Ошибка", f"Поле '{key}' обязательно для заполнения")
                        return
                    data[key] = value

                # Создание клиента
                client = Client(
                    full_name=data['full_name'],
                    email=data['email'],
                    phone=data['phone'],
                    address=data.get('address', ''),
                    city=data.get('city', '')
                )

                # Сохранение в БД
                self.db.add_client(client)

                # Обновление таблицы
                self.load_clients()

                # Закрытие диалога
                dialog.destroy()
                messagebox.showinfo("Успех", "Клиент успешно добавлен")

            except ValueError as e:
                messagebox.showerror("Ошибка", str(e))
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить клиента: {str(e)}")

        ttk.Button(button_frame, text="Сохранить", command=save_client).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

        # Настройка колонок
        dialog.columnconfigure(1, weight=1)

    def edit_client_dialog(self):
        """Диалог редактирования клиента."""
        # Получение выбранного клиента
        selection = self.clients_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите клиента для редактирования")
            return

        item = self.clients_tree.item(selection[0])
        client_id = item['values'][0]

        # Загрузка клиента из БД
        client = self.db.get_client(client_id)
        if not client:
            messagebox.showerror("Ошибка", "Клиент не найден")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Редактировать клиента")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        # Поля формы
        fields = [
            ("ФИО", "full_name"),
            ("Email", "email"),
            ("Телефон", "phone"),
            ("Адрес", "address"),
            ("Город", "city")
        ]

        entries = {}

        for i, (label, key) in enumerate(fields):
            ttk.Label(dialog, text=label + ":").grid(row=i, column=0, sticky=tk.W, padx=10, pady=5)
            entry = ttk.Entry(dialog, width=30)

            # Заполнение текущими значениями
            if key == 'full_name':
                entry.insert(0, client.full_name)
            elif key == 'email':
                entry.insert(0, client.email)
            elif key == 'phone':
                entry.insert(0, client.phone)
            elif key == 'address':
                entry.insert(0, client.address)
            elif key == 'city':
                entry.insert(0, client.city)

            entry.grid(row=i, column=1, padx=10, pady=5, sticky=tk.EW)
            entries[key] = entry

        # Кнопки
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)

        def save_changes():
            try:
                # Сбор данных из полей
                data = {}
                for key, entry in entries.items():
                    value = entry.get().strip()
                    if not value and key in ['full_name', 'email', 'phone']:
                        messagebox.showerror("Ошибка", f"Поле '{key}' обязательно для заполнения")
                        return
                    data[key] = value

                # Обновление клиента
                client.full_name = data['full_name']
                client.email = data['email']
                client.phone = data['phone']
                client.address = data.get('address', '')
                client.city = data.get('city', '')

                # Сохранение в БД
                if self.db.update_client(client):
                    # Обновление таблицы
                    self.load_clients()

                    # Закрытие диалога
                    dialog.destroy()
                    messagebox.showinfo("Успех", "Данные клиента успешно обновлены")
                else:
                    messagebox.showerror("Ошибка", "Не удалось обновить данные клиента")

            except ValueError as e:
                messagebox.showerror("Ошибка", str(e))
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось обновить клиента: {str(e)}")

        ttk.Button(button_frame, text="Сохранить", command=save_changes).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

        # Настройка колонок
        dialog.columnconfigure(1, weight=1)

    def delete_client(self):
        """Удаление выбранного клиента."""
        # Получение выбранного клиента
        selection = self.clients_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите клиента для удаления")
            return

        item = self.clients_tree.item(selection[0])
        client_id = item['values'][0]
        client_name = item['values'][1]

        # Подтверждение удаления
        if not messagebox.askyesno("Подтверждение", f"Удалить клиента '{client_name}'?"):
            return

        try:
            # Удаление из БД
            if self.db.delete_client(client_id):
                # Обновление таблицы
                self.load_clients()
                messagebox.showinfo("Успех", "Клиент успешно удален")
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить клиента")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить клиента: {str(e)}")

    def add_product_dialog(self):
        """Диалог добавления нового товара."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить товар")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()

        # Поля формы
        fields = [
            ("Название", "name"),
            ("Цена", "price"),
            ("Категория", "category"),
            ("Описание", "description")
        ]

        entries = {}

        for i, (label, key) in enumerate(fields):
            ttk.Label(dialog, text=label + ":").grid(row=i, column=0, sticky=tk.W, padx=10, pady=5)

            if key == 'category':
                # Выпадающий список для категории
                categories = ["Электроника", "Одежда", "Книги", "Продукты", "Другое"]
                combo = ttk.Combobox(dialog, values=categories, state="readonly", width=27)
                combo.grid(row=i, column=1, padx=10, pady=5, sticky=tk.EW)
                entries[key] = combo
            elif key == 'description':
                # Многострочное поле для описания
                text = tk.Text(dialog, height=5, width=30)
                scrollbar = ttk.Scrollbar(dialog, orient=tk.VERTICAL, command=text.yview)
                text.configure(yscrollcommand=scrollbar.set)

                text.grid(row=i, column=1, padx=10, pady=5, sticky=tk.EW)
                scrollbar.grid(row=i, column=2, sticky=tk.NS, pady=5)
                entries[key] = text
            else:
                entry = ttk.Entry(dialog, width=30)
                entry.grid(row=i, column=1, padx=10, pady=5, sticky=tk.EW)
                entries[key] = entry

        # Кнопки
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=len(fields), column=0, columnspan=3, pady=20)

        def save_product():
            try:
                # Сбор данных из полей
                data = {}
                for key, widget in entries.items():
                    if key == 'description':
                        value = widget.get("1.0", tk.END).strip()
                    else:
                        value = widget.get().strip()

                    if not value and key in ['name', 'price', 'category']:
                        messagebox.showerror("Ошибка", f"Поле '{key}' обязательно для заполнения")
                        return
                    data[key] = value

                # Проверка цены
                try:
                    price = float(data['price'])
                    if price <= 0:
                        raise ValueError
                except ValueError:
                    messagebox.showerror("Ошибка", "Цена должна быть положительным числом")
                    return

                # Создание товара
                product = Product(
                    name=data['name'],
                    price=price,
                    category=data['category'],
                    description=data.get('description', '')
                )

                # Сохранение в БД
                self.db.add_product(product)

                # Обновление таблицы
                self.load_products()

                # Закрытие диалога
                dialog.destroy()
                messagebox.showinfo("Успех", "Товар успешно добавлен")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить товар: {str(e)}")

        ttk.Button(button_frame, text="Сохранить", command=save_product).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

        # Настройка колонок
        dialog.columnconfigure(1, weight=1)

    def edit_product_dialog(self):
        """Диалог редактирования товара."""
        # Получение выбранного товара
        selection = self.products_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите товар для редактирования")
            return

        item = self.products_tree.item(selection[0])
        product_id = item['values'][0]

        # Загрузка товара из БД
        product = self.db.get_product(product_id)
        if not product:
            messagebox.showerror("Ошибка", "Товар не найден")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Редактировать товар")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()

        # Поля формы
        fields = [
            ("Название", "name"),
            ("Цена", "price"),
            ("Категория", "category"),
            ("Описание", "description")
        ]

        entries = {}

        for i, (label, key) in enumerate(fields):
            ttk.Label(dialog, text=label + ":").grid(row=i, column=0, sticky=tk.W, padx=10, pady=5)

            if key == 'category':
                # Выпадающий список для категории
                categories = ["Электроника", "Одежда", "Книги", "Продукты", "Другое"]
                combo = ttk.Combobox(dialog, values=categories, state="readonly", width=27)
                combo.set(product.category)
                combo.grid(row=i, column=1, padx=10, pady=5, sticky=tk.EW)
                entries[key] = combo
            elif key == 'description':
                # Многострочное поле для описания
                text = tk.Text(dialog, height=5, width=30)
                text.insert("1.0", product.description)
                scrollbar = ttk.Scrollbar(dialog, orient=tk.VERTICAL, command=text.yview)
                text.configure(yscrollcommand=scrollbar.set)

                text.grid(row=i, column=1, padx=10, pady=5, sticky=tk.EW)
                scrollbar.grid(row=i, column=2, sticky=tk.NS, pady=5)
                entries[key] = text
            else:
                entry = ttk.Entry(dialog, width=30)

                # Заполнение текущими значениями
                if key == 'name':
                    entry.insert(0, product.name)
                elif key == 'price':
                    entry.insert(0, str(product.price))

                entry.grid(row=i, column=1, padx=10, pady=5, sticky=tk.EW)
                entries[key] = entry

        # Кнопки
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=len(fields), column=0, columnspan=3, pady=20)

        def save_changes():
            try:
                # Сбор данных из полей
                data = {}
                for key, widget in entries.items():
                    if key == 'description':
                        value = widget.get("1.0", tk.END).strip()
                    else:
                        value = widget.get().strip()

                    if not value and key in ['name', 'price', 'category']:
                        messagebox.showerror("Ошибка", f"Поле '{key}' обязательно для заполнения")
                        return
                    data[key] = value

                # Проверка цены
                try:
                    price = float(data['price'])
                    if price <= 0:
                        raise ValueError
                except ValueError:
                    messagebox.showerror("Ошибка", "Цена должна быть положительным числом")
                    return

                # Обновление товара
                product.name = data['name']
                product.price = price
                product.category = data['category']
                product.description = data.get('description', '')

                # Сохранение в БД
                if self.db.update_product(product):
                    # Обновление таблицы
                    self.load_products()

                    # Закрытие диалога
                    dialog.destroy()
                    messagebox.showinfo("Успех", "Данные товара успешно обновлены")
                else:
                    messagebox.showerror("Ошибка", "Не удалось обновить данные товара")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось обновить товар: {str(e)}")

        ttk.Button(button_frame, text="Сохранить", command=save_changes).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

        # Настройка колонок
        dialog.columnconfigure(1, weight=1)

    def delete_product(self):
        """Удаление выбранного товара."""
        # Получение выбранного товара
        selection = self.products_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите товар для удаления")
            return

        item = self.products_tree.item(selection[0])
        product_id = item['values'][0]
        product_name = item['values'][1]

        # Подтверждение удаления
        if not messagebox.askyesno("Подтверждение", f"Удалить товар '{product_name}'?"):
            return

        try:
            # Удаление из БД
            if self.db.delete_product(product_id):
                # Обновление таблицы
                self.load_products()
                messagebox.showinfo("Успех", "Товар успешно удален")
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить товар")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить товар: {str(e)}")

    def create_order_dialog(self):
        """Диалог создания нового заказа."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Создать заказ")
        dialog.geometry("800x600")
        dialog.transient(self.root)
        dialog.grab_set()

        # Фрейм для выбора клиента
        client_frame = ttk.LabelFrame(dialog, text="Клиент", padding=10)
        client_frame.pack(fill=tk.X, padx=10, pady=5)

        # Выбор клиента
        ttk.Label(client_frame, text="Клиент:").grid(row=0, column=0, sticky=tk.W, pady=5)

        clients = self.db.get_all_clients()
        client_names = [f"{c.id}: {c.full_name} ({c.email})" for c in clients]
        client_ids = [c.id for c in clients]

        self.selected_client_id = tk.IntVar()

        client_combo = ttk.Combobox(client_frame, values=client_names, state="readonly", width=50)
        client_combo.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)

        def on_client_select(event):
            selection = client_combo.current()
            if selection >= 0:
                self.selected_client_id.set(client_ids[selection])

        client_combo.bind('<<ComboboxSelected>>', on_client_select)

        # Фрейм для добавления товаров
        products_frame = ttk.LabelFrame(dialog, text="Товары в заказе", padding=10)
        products_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Таблица товаров в заказе
        columns = ("Товар", "Цена", "Количество", "Сумма")
        self.order_items_tree = ttk.Treeview(products_frame, columns=columns, show='headings', height=8)

        for col in columns:
            self.order_items_tree.heading(col, text=col)
            self.order_items_tree.column(col, width=100)

        # Полосы прокрутки
        scrollbar = ttk.Scrollbar(products_frame, orient=tk.VERTICAL, command=self.order_items_tree.yview)
        self.order_items_tree.configure(yscrollcommand=scrollbar.set)

        self.order_items_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Панель для добавления товара
        add_product_frame = ttk.Frame(products_frame)
        add_product_frame.pack(fill=tk.X, pady=5)

        ttk.Label(add_product_frame, text="Товар:").pack(side=tk.LEFT, padx=2)

        products = self.db.get_all_products()
        product_names = [f"{p.id}: {p.name} ({p.price} руб.)" for p in products]
        product_ids = [p.id for p in products]
        product_prices = [p.price for p in products]

        self.selected_product_id = tk.IntVar()
        self.selected_product_price = tk.DoubleVar()

        product_combo = ttk.Combobox(add_product_frame, values=product_names, state="readonly", width=40)
        product_combo.pack(side=tk.LEFT, padx=2)

        def on_product_select(event):
            selection = product_combo.current()
            if selection >= 0:
                self.selected_product_id.set(product_ids[selection])
                self.selected_product_price.set(product_prices[selection])
                quantity_entry.config(state='normal')

        product_combo.bind('<<ComboboxSelected>>', on_product_select)

        ttk.Label(add_product_frame, text="Количество:").pack(side=tk.LEFT, padx=2)
        quantity_var = tk.StringVar(value="1")
        quantity_entry = ttk.Entry(add_product_frame, textvariable=quantity_var, width=10, state='disabled')
        quantity_entry.pack(side=tk.LEFT, padx=2)

        def add_product_to_order():
            try:
                product_id = self.selected_product_id.get()
                if product_id == 0:
                    messagebox.showwarning("Внимание", "Выберите товар")
                    return

                quantity = int(quantity_var.get())
                if quantity <= 0:
                    messagebox.showwarning("Внимание", "Количество должно быть положительным числом")
                    return

                price = self.selected_product_price.get()
                total = price * quantity

                # Добавление в таблицу
                product_name = product_combo.get()
                self.order_items_tree.insert('', tk.END, values=(
                    product_name.split(':')[1].strip(),
                    f"{price:.2f} руб.",
                    quantity,
                    f"{total:.2f} руб."
                ), tags=(str(product_id),))

                # Обновление итоговой суммы
                update_total()

                # Сброс выбора
                product_combo.set('')
                quantity_var.set("1")
                quantity_entry.config(state='disabled')
                self.selected_product_id.set(0)

            except ValueError:
                messagebox.showerror("Ошибка", "Количество должно быть целым числом")

        ttk.Button(add_product_frame, text="Добавить",
                   command=add_product_to_order).pack(side=tk.LEFT, padx=10)

        def remove_selected_product():
            selection = self.order_items_tree.selection()
            if selection:
                self.order_items_tree.delete(selection)
                update_total()

        ttk.Button(add_product_frame, text="Удалить выбранный",
                   command=remove_selected_product).pack(side=tk.LEFT, padx=2)

        # Итоговая сумма
        total_frame = ttk.Frame(dialog)
        total_frame.pack(fill=tk.X, padx=10, pady=5)

        self.total_label = ttk.Label(total_frame, text="Итого: 0.00 руб.", font=('Arial', 11, 'bold'))
        self.total_label.pack(side=tk.RIGHT)

        def update_total():
            total = 0.0
            for item in self.order_items_tree.get_children():
                values = self.order_items_tree.item(item)['values']
                total += float(values[3].split()[0])  # Извлекаем число из строки "XX.XX руб."

            self.total_label.config(text=f"Итого: {total:.2f} руб.")

        # Кнопки
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        def save_order():
            try:
                # Проверка клиента
                client_id = self.selected_client_id.get()
                if client_id == 0:
                    messagebox.showwarning("Внимание", "Выберите клиента")
                    return

                # Проверка товаров
                items = self.order_items_tree.get_children()
                if not items:
                    messagebox.showwarning("Внимание", "Добавьте хотя бы один товар в заказ")
                    return

                # Создание заказа
                order = Order(
                    client_id=client_id,
                    order_date=datetime.now().strftime('%Y-%m-%d'),
                    status="новый"
                )

                # Добавление товаров в заказ
                for item in items:
                    values = self.order_items_tree.item(item)
                    tags = values['tags']
                    if tags:
                        product_id = int(tags[0])

                        # Получение цены и количества из значений
                        price_str = values['values'][1]  # "XX.XX руб."
                        price = float(price_str.split()[0])
                        quantity = int(values['values'][2])

                        order.add_item(OrderItem(
                            product_id=product_id,
                            quantity=quantity,
                            unit_price=price
                        ))

                # Сохранение заказа в БД
                order_id = self.db.add_order(order)

                # Обновление таблицы заказов
                self.load_orders()

                # Закрытие диалога
                dialog.destroy()
                messagebox.showinfo("Успех", f"Заказ #{order_id} успешно создан")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось создать заказ: {str(e)}")

        ttk.Button(button_frame, text="Создать заказ",
                   command=save_order, style='Success.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена",
                   command=dialog.destroy).pack(side=tk.LEFT, padx=5)

        # Настройка колонок
        dialog.columnconfigure(0, weight=1)
        client_frame.columnconfigure(1, weight=1)

    def change_order_status_dialog(self):
        """Диалог изменения статуса заказа."""
        # Получение выбранного заказа
        selection = self.orders_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите заказ для изменения статуса")
            return

        item = self.orders_tree.item(selection[0])
        order_id = item['values'][0]

        dialog = tk.Toplevel(self.root)
        dialog.title("Изменить статус заказа")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()

        # Выбор статуса
        ttk.Label(dialog, text="Новый статус:").pack(pady=10)

        status_var = tk.StringVar()
        statuses = ["новый", "в обработке", "отгружен", "доставлен", "отменен"]
        status_combo = ttk.Combobox(dialog, textvariable=status_var,
                                    values=statuses, state="readonly", width=20)
        status_combo.pack(pady=5)

        # Кнопки
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)

        def save_status():
            new_status = status_var.get()
            if not new_status:
                messagebox.showwarning("Внимание", "Выберите статус")
                return

            try:
                if self.db.update_order_status(order_id, new_status):
                    # Обновление таблицы
                    self.load_orders()

                    # Закрытие диалога
                    dialog.destroy()
                    messagebox.showinfo("Успех", "Статус заказа успешно изменен")
                else:
                    messagebox.showerror("Ошибка", "Не удалось изменить статус заказа")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось изменить статус: {str(e)}")

        ttk.Button(button_frame, text="Сохранить",
                   command=save_status).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена",
                   command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    def delete_order(self):
        """Удаление выбранного заказа."""
        # Получение выбранного заказа
        selection = self.orders_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите заказ для удаления")
            return

        item = self.orders_tree.item(selection[0])
        order_id = item['values'][0]
        order_date = item['values'][2]

        # Подтверждение удаления
        if not messagebox.askyesno("Подтверждение", f"Удалить заказ #{order_id} от {order_date}?"):
            return

        try:
            # Удаление из БД
            if self.db.delete_order(order_id):
                # Обновление таблицы
                self.load_orders()
                messagebox.showinfo("Успех", "Заказ успешно удален")
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить заказ")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить заказ: {str(e)}")

    def show_order_details(self):
        """Показать детали выбранного заказа."""
        # Получение выбранного заказа
        selection = self.orders_tree.selection()
        if not selection:
            return

        item = self.orders_tree.item(selection[0])
        order_id = item['values'][0]

        # Загрузка заказа из БД
        order = self.db.get_order(order_id)
        if not order:
            messagebox.showerror("Ошибка", "Заказ не найден")
            return

        # Загрузка клиента
        client = self.db.get_client(order.client_id)

        dialog = tk.Toplevel(self.root)
        dialog.title(f"Детали заказа #{order_id}")
        dialog.geometry("600x400")
        dialog.transient(self.root)

        # Информация о заказе
        info_frame = ttk.LabelFrame(dialog, text="Информация о заказе", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=5)

        info_text = f"""
Клиент: {client.full_name if client else 'Неизвестный клиент'}
Дата заказа: {order.order_date}
Статус: {order.status}
Общая сумма: {order.total_amount:.2f} руб.
Количество товаров: {order.item_count}
"""

        ttk.Label(info_frame, text=info_text, justify=tk.LEFT).pack(anchor=tk.W)

        # Товары в заказе
        items_frame = ttk.LabelFrame(dialog, text="Товары в заказе", padding=10)
        items_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Таблица товаров
        columns = ("Товар", "Цена за шт.", "Количество", "Сумма")
        items_tree = ttk.Treeview(items_frame, columns=columns, show='headings', height=10)

        for col in columns:
            items_tree.heading(col, text=col)
            items_tree.column(col, width=100)

        # Заполнение таблицы
        for item in order.items:
            product = self.db.get_product(item.product_id)
            product_name = product.name if product else f"Товар #{item.product_id}"

            items_tree.insert('', tk.END, values=(
                product_name,
                f"{item.unit_price:.2f} руб.",
                item.quantity,
                f"{item.total_price:.2f} руб."
            ))

        # Полосы прокрутки
        scrollbar = ttk.Scrollbar(items_frame, orient=tk.VERTICAL, command=items_tree.yview)
        items_tree.configure(yscrollcommand=scrollbar.set)

        items_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопка закрытия
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(button_frame, text="Закрыть",
                   command=dialog.destroy).pack(side=tk.RIGHT)

    def update_analysis(self):
        """Обновление аналитики."""
        try:
            # Очистка предыдущих графиков
            for widget in self.analysis_frame.winfo_children():
                widget.destroy()

            # Получение данных для анализа
            analysis_type = self.analysis_var.get()
            period = self.period_var.get()

            # Определение дат периода
            end_date = datetime.now()

            if period == "7 дней":
                start_date = end_date - timedelta(days=7)
            elif period == "30 дней":
                start_date = end_date - timedelta(days=30)
            elif period == "90 дней":
                start_date = end_date - timedelta(days=90)
            elif period == "Год":
                start_date = end_date - timedelta(days=365)
            else:  # Все время
                # Берем дату год назад для демонстрации
                start_date = end_date - timedelta(days=365)

            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')

            # Создание графика в зависимости от типа анализа
            fig = None

            if analysis_type == "Динамика продаж":
                fig = self.analyzer.plot_sales_dynamics(start_date_str, end_date_str)

            elif analysis_type == "Топ товаров":
                fig = self.analyzer.plot_top_products(start_date_str, end_date_str)

            elif analysis_type == "Топ клиентов":
                fig = self.analyzer.plot_top_clients(start_date_str, end_date_str)

            elif analysis_type == "Распределение по категориям":
                fig = self.analyzer.plot_category_distribution(start_date_str, end_date_str)

            elif analysis_type == "Граф связей клиентов":
                fig = self.analyzer.plot_client_network(start_date_str, end_date_str)

            if fig:
                # Встраивание графика в Tkinter
                canvas = FigureCanvasTkAgg(fig, self.analysis_frame)
                canvas.draw()
                canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

                # Обновление статистики
                stats = self.db.get_sales_statistics(start_date_str, end_date_str)
                self.update_stats_label(stats)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось построить график: {str(e)}")

    def update_stats_label(self, stats: Dict[str, Any]):
        """Обновление метки со статистикой."""
        if not stats:
            self.stats_label.config(text="Нет данных для отображения")
            return

        text = f"""
        Всего заказов: {stats.get('order_count', 0)}
        Общая выручка: {stats.get('total_revenue', 0):.2f} руб.
        Средний чек: {stats.get('avg_order_value', 0):.2f} руб.
        """

        self.stats_label.config(text=text)

    def export_data(self):
        """Экспорт данных в файл."""
        # Получение настроек экспорта
        data_type = self.export_type_var.get()
        file_format = self.export_format_var.get()

        # Определение расширения файла
        extension = '.csv' if file_format == 'csv' else '.json'

        # Выбор файла для сохранения
        filepath = filedialog.asksaveasfilename(
            defaultextension=extension,
            filetypes=[
                (f"{file_format.upper()} files", f"*{extension}"),
                ("All files", "*.*")
            ]
        )

        if not filepath:
            return

        try:
            if file_format == 'csv':
                success = self.db.export_to_csv(filepath, data_type)
            else:  # json
                success = self.db.export_to_json(filepath, data_type)

            if success:
                messagebox.showinfo("Успех", f"Данные успешно экспортированы в {filepath}")
                self.add_to_info_panel(f"Экспорт данных: {data_type} -> {filepath}")
            else:
                messagebox.showerror("Ошибка", "Не удалось экспортировать данные")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка экспорта: {str(e)}")

    def import_data(self):
        """Импорт данных из файла."""
        # Получение настроек импорта
        data_type = self.import_type_var.get()
        file_format = self.import_format_var.get()

        # Определение расширения файла
        extension = '.csv' if file_format == 'csv' else '.json'

        # Выбор файла для импорта
        filepath = filedialog.askopenfilename(
            filetypes=[
                (f"{file_format.upper()} files", f"*{extension}"),
                ("All files", "*.*")
            ]
        )

        if not filepath:
            return

        # Подтверждение импорта
        if not messagebox.askyesno("Подтверждение",
                                   f"Импортировать данные из {filepath}? Существующие данные не будут удалены."):
            return

        try:
            if file_format == 'csv':
                count = self.db.import_from_csv(filepath, data_type)
            else:  # json
                count = self.db.import_from_json(filepath, data_type)

            if count > 0:
                messagebox.showinfo("Успех", f"Импортировано {count} записей")
                self.add_to_info_panel(f"Импорт данных: {filepath} -> {count} записей")

                # Обновление соответствующих таблиц
                if data_type == 'clients':
                    self.load_clients()
                elif data_type == 'products':
                    self.load_products()

            else:
                messagebox.showwarning("Внимание", "Не удалось импортировать данные")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка импорта: {str(e)}")

    def update_info_panel(self):
        """Обновление информационной панели."""
        # Очистка текста
        self.info_text.delete(1.0, tk.END)

        # Добавление информации
        clients_count = len(self.db.get_all_clients())
        products_count = len(self.db.get_all_products())
        orders_count = len(self.db.get_all_orders())

        info = f"""Информация о системе:

Клиенты: {clients_count}
Товары: {products_count}
Заказы: {orders_count}

Последние действия:
"""

        self.info_text.insert(1.0, info)

    def add_to_info_panel(self, message: str):
        """Добавление сообщения в информационную панель."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.info_text.insert(tk.END, f"\n[{timestamp}] {message}")
        self.info_text.see(tk.END)

    def backup_database(self):
        """Создание резервной копии базы данных."""
        filepath = filedialog.asksaveasfilename(
            defaultextension='.sql',
            filetypes=[("SQL files", "*.sql"), ("All files", "*.*")]
        )

        if not filepath:
            return

        try:
            if self.db.backup_database(filepath):
                messagebox.showinfo("Успех", f"Резервная копия создана: {filepath}")
                self.add_to_info_panel(f"Создана резервная копия: {filepath}")
            else:
                messagebox.showerror("Ошибка", "Не удалось создать резервную копию")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка создания резервной копии: {str(e)}")

    def show_about(self):
        """Показать информацию о программе."""
        about_text = """
Система учёта заказов интернет-магазина

Версия: 1.0.0
Автор: Итоговый проект по Python

Функционал:
- Управление клиентами, товарами и заказами
- Аналитика и визуализация данных
- Импорт/экспорт данных
- Резервное копирование базы данных

© 2024 Все права защищены.
"""

        messagebox.showinfo("О программе", about_text)