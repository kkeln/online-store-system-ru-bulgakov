#!/usr/bin/env python3
"""
Основной модуль приложения системы учёта заказов.
Точка входа в программу.
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os

# Добавляем текущую директорию в путь для импорта модулей
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui import MainApplication
from db import Database


def main():
    """
    Основная функция запуска приложения.

    Returns
    -------
    None
    """
    try:
        # Инициализация базы данных
        db = Database()
        db.init_db()

        # Создание основного окна приложения
        root = tk.Tk()
        root.title("Система учёта заказов интернет-магазина")
        root.geometry("1200x700")

        # Создание главного приложения
        app = MainApplication(root, db)

        # Запуск основного цикла обработки событий
        root.mainloop()

    except Exception as e:
        messagebox.showerror("Ошибка запуска", f"Не удалось запустить приложение: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()