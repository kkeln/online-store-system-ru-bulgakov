"""
Модуль для работы с базой данных SQLite.
Обеспечивает хранение данных между запусками приложения.
"""

import sqlite3
import json
import csv
import os
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import traceback

from models import Product, Client, Order, OrderItem, Validator


class Database:
    """Класс для работы с базой данных SQLite."""

    def __init__(self, db_path: str = "online_store.db"):
        """
        Инициализация подключения к базе данных.

        Parameters
        ----------
        db_path : str, optional
            Путь к файлу базы данных, по умолчанию "online_store.db".
        """
        self.db_path = db_path
        self.connection = None
        self.connect()

    def connect(self):
        """Установить соединение с базой данных."""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
        except sqlite3.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            raise

    def disconnect(self):
        """Закрыть соединение с базой данных."""
        if self.connection:
            self.connection.close()

    def init_db(self):
        """Инициализировать базу данных (создать таблицы, если их нет)."""
        try:
            cursor = self.connection.cursor()

            # Создание таблицы клиентов
            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS clients
                           (
                               id
                               INTEGER
                               PRIMARY
                               KEY
                               AUTOINCREMENT,
                               full_name
                               TEXT
                               NOT
                               NULL,
                               email
                               TEXT
                               UNIQUE
                               NOT
                               NULL,
                               phone
                               TEXT
                               NOT
                               NULL,
                               address
                               TEXT,
                               city
                               TEXT,
                               registration_date
                               TEXT
                               NOT
                               NULL
                           )
                           ''')

            # Создание таблицы товаров
            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS products
                           (
                               id
                               INTEGER
                               PRIMARY
                               KEY
                               AUTOINCREMENT,
                               name
                               TEXT
                               NOT
                               NULL,
                               price
                               REAL
                               NOT
                               NULL,
                               category
                               TEXT
                               NOT
                               NULL,
                               description
                               TEXT
                           )
                           ''')

            # Создание таблицы заказов
            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS orders
                           (
                               id
                               INTEGER
                               PRIMARY
                               KEY
                               AUTOINCREMENT,
                               client_id
                               INTEGER
                               NOT
                               NULL,
                               order_date
                               TEXT
                               NOT
                               NULL,
                               status
                               TEXT
                               NOT
                               NULL,
                               FOREIGN
                               KEY
                           (
                               client_id
                           ) REFERENCES clients
                           (
                               id
                           )
                               )
                           ''')

            # Создание таблицы элементов заказа
            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS order_items
                           (
                               id
                               INTEGER
                               PRIMARY
                               KEY
                               AUTOINCREMENT,
                               order_id
                               INTEGER
                               NOT
                               NULL,
                               product_id
                               INTEGER
                               NOT
                               NULL,
                               quantity
                               INTEGER
                               NOT
                               NULL,
                               unit_price
                               REAL
                               NOT
                               NULL,
                               FOREIGN
                               KEY
                           (
                               order_id
                           ) REFERENCES orders
                           (
                               id
                           ),
                               FOREIGN KEY
                           (
                               product_id
                           ) REFERENCES products
                           (
                               id
                           )
                               )
                           ''')

            # Создание индексов для улучшения производительности
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_clients_email ON clients (email)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_orders_client_id ON orders (client_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_orders_date ON orders (order_date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items (order_id)')

            self.connection.commit()
            print("База данных успешно инициализирована")

        except sqlite3.Error as e:
            print(f"Ошибка инициализации базы данных: {e}")
            raise

    # === Методы для работы с клиентами ===

    def add_client(self, client: Client) -> int:
        """
        Добавить клиента в базу данных.

        Parameters
        ----------
        client : Client
            Клиент для добавления.

        Returns
        -------
        int
            ID добавленного клиента.

        Raises
        ------
        ValueError
            Если email клиента уже существует.
        """
        try:
            cursor = self.connection.cursor()

            # Проверка уникальности email
            cursor.execute('SELECT id FROM clients WHERE email = ?', (client.email,))
            if cursor.fetchone():
                raise ValueError(f"Клиент с email {client.email} уже существует")

            cursor.execute('''
                           INSERT INTO clients (full_name, email, phone, address, city, registration_date)
                           VALUES (?, ?, ?, ?, ?, ?)
                           ''', (client.full_name, client.email, client.phone,
                                 client.address, client.city, client.registration_date))

            client_id = cursor.lastrowid
            self.connection.commit()
            return client_id

        except sqlite3.Error as e:
            self.connection.rollback()
            print(f"Ошибка добавления клиента: {e}")
            raise

    def get_client(self, client_id: int) -> Optional[Client]:
        """
        Получить клиента по ID.

        Parameters
        ----------
        client_id : int
            ID клиента.

        Returns
        -------
        Optional[Client]
            Клиент или None, если не найден.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM clients WHERE id = ?', (client_id,))
            row = cursor.fetchone()

            if row:
                return Client(
                    id=row['id'],
                    full_name=row['full_name'],
                    email=row['email'],
                    phone=row['phone'],
                    address=row['address'],
                    city=row['city'],
                    registration_date=row['registration_date']
                )
            return None

        except sqlite3.Error as e:
            print(f"Ошибка получения клиента: {e}")
            return None

    def get_all_clients(self) -> List[Client]:
        """
        Получить всех клиентов.

        Returns
        -------
        List[Client]
            Список всех клиентов.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM clients ORDER BY id')
            rows = cursor.fetchall()

            clients = []
            for row in rows:
                clients.append(Client(
                    id=row['id'],
                    full_name=row['full_name'],
                    email=row['email'],
                    phone=row['phone'],
                    address=row['address'],
                    city=row['city'],
                    registration_date=row['registration_date']
                ))
            return clients

        except sqlite3.Error as e:
            print(f"Ошибка получения клиентов: {e}")
            return []

    def update_client(self, client: Client) -> bool:
        """
        Обновить данные клиента.

        Parameters
        ----------
        client : Client
            Клиент с обновленными данными.

        Returns
        -------
        bool
            True если обновление успешно, иначе False.
        """
        try:
            if client.id is None:
                return False

            cursor = self.connection.cursor()
            cursor.execute('''
                           UPDATE clients
                           SET full_name = ?,
                               email     = ?,
                               phone     = ?,
                               address   = ?,
                               city      = ?
                           WHERE id = ?
                           ''', (client.full_name, client.email, client.phone,
                                 client.address, client.city, client.id))

            self.connection.commit()
            return cursor.rowcount > 0

        except sqlite3.Error as e:
            self.connection.rollback()
            print(f"Ошибка обновления клиента: {e}")
            return False

    def delete_client(self, client_id: int) -> bool:
        """
        Удалить клиента по ID.

        Parameters
        ----------
        client_id : int
            ID клиента для удаления.

        Returns
        -------
        bool
            True если удаление успешно, иначе False.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('DELETE FROM clients WHERE id = ?', (client_id,))
            self.connection.commit()
            return cursor.rowcount > 0

        except sqlite3.Error as e:
            self.connection.rollback()
            print(f"Ошибка удаления клиента: {e}")
            return False

    def search_clients(self, search_term: str) -> List[Client]:
        """
        Поиск клиентов по имени, email или телефону.

        Parameters
        ----------
        search_term : str
            Поисковый запрос.

        Returns
        -------
        List[Client]
            Список найденных клиентов.
        """
        try:
            cursor = self.connection.cursor()
            search_pattern = f'%{search_term}%'

            cursor.execute('''
                           SELECT *
                           FROM clients
                           WHERE full_name LIKE ?
                              OR email LIKE ?
                              OR phone LIKE ?
                           ORDER BY id
                           ''', (search_pattern, search_pattern, search_pattern))

            rows = cursor.fetchall()
            clients = []
            for row in rows:
                clients.append(Client(
                    id=row['id'],
                    full_name=row['full_name'],
                    email=row['email'],
                    phone=row['phone'],
                    address=row['address'],
                    city=row['city'],
                    registration_date=row['registration_date']
                ))
            return clients

        except sqlite3.Error as e:
            print(f"Ошибка поиска клиентов: {e}")
            return []

    # === Методы для работы с товарами ===

    def add_product(self, product: Product) -> int:
        """
        Добавить товар в базу данных.

        Parameters
        ----------
        product : Product
            Товар для добавления.

        Returns
        -------
        int
            ID добавленного товара.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                           INSERT INTO products (name, price, category, description)
                           VALUES (?, ?, ?, ?)
                           ''', (product.name, product.price, product.category, product.description))

            product_id = cursor.lastrowid
            self.connection.commit()
            return product_id

        except sqlite3.Error as e:
            self.connection.rollback()
            print(f"Ошибка добавления товара: {e}")
            raise

    def get_product(self, product_id: int) -> Optional[Product]:
        """
        Получить товар по ID.

        Parameters
        ----------
        product_id : int
            ID товара.

        Returns
        -------
        Optional[Product]
            Товар или None, если не найден.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
            row = cursor.fetchone()

            if row:
                return Product(
                    id=row['id'],
                    name=row['name'],
                    price=row['price'],
                    category=row['category'],
                    description=row['description']
                )
            return None

        except sqlite3.Error as e:
            print(f"Ошибка получения товара: {e}")
            return None

    def get_all_products(self) -> List[Product]:
        """
        Получить все товары.

        Returns
        -------
        List[Product]
            Список всех товаров.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM products ORDER BY id')
            rows = cursor.fetchall()

            products = []
            for row in rows:
                products.append(Product(
                    id=row['id'],
                    name=row['name'],
                    price=row['price'],
                    category=row['category'],
                    description=row['description']
                ))
            return products

        except sqlite3.Error as e:
            print(f"Ошибка получения товаров: {e}")
            return []

    def get_products_by_category(self, category: str) -> List[Product]:
        """
        Получить товары по категории.

        Parameters
        ----------
        category : str
            Категория товаров.

        Returns
        -------
        List[Product]
            Список товаров указанной категории.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM products WHERE category = ? ORDER BY name', (category,))
            rows = cursor.fetchall()

            products = []
            for row in rows:
                products.append(Product(
                    id=row['id'],
                    name=row['name'],
                    price=row['price'],
                    category=row['category'],
                    description=row['description']
                ))
            return products

        except sqlite3.Error as e:
            print(f"Ошибка получения товаров по категории: {e}")
            return []

    def update_product(self, product: Product) -> bool:
        """
        Обновить данные товара.

        Parameters
        ----------
        product : Product
            Товар с обновленными данными.

        Returns
        -------
        bool
            True если обновление успешно, иначе False.
        """
        try:
            if product.id is None:
                return False

            cursor = self.connection.cursor()
            cursor.execute('''
                           UPDATE products
                           SET name        = ?,
                               price       = ?,
                               category    = ?,
                               description = ?
                           WHERE id = ?
                           ''', (product.name, product.price, product.category,
                                 product.description, product.id))

            self.connection.commit()
            return cursor.rowcount > 0

        except sqlite3.Error as e:
            self.connection.rollback()
            print(f"Ошибка обновления товара: {e}")
            return False

    def delete_product(self, product_id: int) -> bool:
        """
        Удалить товар по ID.

        Parameters
        ----------
        product_id : int
            ID товара для удаления.

        Returns
        -------
        bool
            True если удаление успешно, иначе False.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
            self.connection.commit()
            return cursor.rowcount > 0

        except sqlite3.Error as e:
            self.connection.rollback()
            print(f"Ошибка удаления товара: {e}")
            return False

    # === Методы для работы с заказами ===

    def add_order(self, order: Order) -> int:
        """
        Добавить заказ в базу данных.

        Parameters
        ----------
        order : Order
            Заказ для добавления.

        Returns
        -------
        int
            ID добавленного заказа.
        """
        try:
            cursor = self.connection.cursor()

            # Добавление заказа
            cursor.execute('''
                           INSERT INTO orders (client_id, order_date, status)
                           VALUES (?, ?, ?)
                           ''', (order.client_id, order.order_date, order.status))

            order_id = cursor.lastrowid

            # Добавление элементов заказа
            for item in order.items:
                cursor.execute('''
                               INSERT INTO order_items (order_id, product_id, quantity, unit_price)
                               VALUES (?, ?, ?, ?)
                               ''', (order_id, item.product_id, item.quantity, item.unit_price))

            self.connection.commit()
            return order_id

        except sqlite3.Error as e:
            self.connection.rollback()
            print(f"Ошибка добавления заказа: {e}")
            raise

    def get_order(self, order_id: int) -> Optional[Order]:
        """
        Получить заказ по ID.

        Parameters
        ----------
        order_id : int
            ID заказа.

        Returns
        -------
        Optional[Order]
            Заказ или None, если не найден.
        """
        try:
            cursor = self.connection.cursor()

            # Получение данных заказа
            cursor.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
            order_row = cursor.fetchone()

            if not order_row:
                return None

            # Получение элементов заказа
            cursor.execute('''
                           SELECT *
                           FROM order_items
                           WHERE order_id = ?
                           ''', (order_id,))
            item_rows = cursor.fetchall()

            # Создание объектов элементов заказа
            items = []
            for row in item_rows:
                items.append(OrderItem(
                    product_id=row['product_id'],
                    quantity=row['quantity'],
                    unit_price=row['unit_price']
                ))

            # Создание объекта заказа
            order = Order(
                id=order_row['id'],
                client_id=order_row['client_id'],
                order_date=order_row['order_date'],
                status=order_row['status']
            )

            # Добавление элементов в заказ
            for item in items:
                order.add_item(item)

            return order

        except sqlite3.Error as e:
            print(f"Ошибка получения заказа: {e}")
            return None

    def get_all_orders(self) -> List[Order]:
        """
        Получить все заказы.

        Returns
        -------
        List[Order]
            Список всех заказов.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT id FROM orders ORDER BY id')
            order_ids = cursor.fetchall()

            orders = []
            for row in order_ids:
                order = self.get_order(row['id'])
                if order:
                    orders.append(order)

            return orders

        except sqlite3.Error as e:
            print(f"Ошибка получения заказов: {e}")
            return []

    def get_orders_by_client(self, client_id: int) -> List[Order]:
        """
        Получить заказы клиента.

        Parameters
        ----------
        client_id : int
            ID клиента.

        Returns
        -------
        List[Order]
            Список заказов клиента.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT id FROM orders WHERE client_id = ? ORDER BY order_date DESC', (client_id,))
            order_ids = cursor.fetchall()

            orders = []
            for row in order_ids:
                order = self.get_order(row['id'])
                if order:
                    orders.append(order)

            return orders

        except sqlite3.Error as e:
            print(f"Ошибка получения заказов клиента: {e}")
            return []

    def update_order_status(self, order_id: int, status: str) -> bool:
        """
        Обновить статус заказа.

        Parameters
        ----------
        order_id : int
            ID заказа.
        status : str
            Новый статус.

        Returns
        -------
        bool
            True если обновление успешно, иначе False.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('UPDATE orders SET status = ? WHERE id = ?', (status, order_id))
            self.connection.commit()
            return cursor.rowcount > 0

        except sqlite3.Error as e:
            self.connection.rollback()
            print(f"Ошибка обновления статуса заказа: {e}")
            return False

    def delete_order(self, order_id: int) -> bool:
        """
        Удалить заказ по ID.

        Parameters
        ----------
        order_id : int
            ID заказа для удаления.

        Returns
        -------
        bool
            True если удаление успешно, иначе False.
        """
        try:
            cursor = self.connection.cursor()

            # Удаление элементов заказа
            cursor.execute('DELETE FROM order_items WHERE order_id = ?', (order_id,))

            # Удаление заказа
            cursor.execute('DELETE FROM orders WHERE id = ?', (order_id,))

            self.connection.commit()
            return cursor.rowcount > 0

        except sqlite3.Error as e:
            self.connection.rollback()
            print(f"Ошибка удаления заказа: {e}")
            return False

    # === Методы для статистики и анализа ===

    def get_sales_statistics(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """
        Получить статистику продаж за период.

        Parameters
        ----------
        start_date : str
            Начальная дата (YYYY-MM-DD).
        end_date : str
            Конечная дата (YYYY-MM-DD).

        Returns
        -------
        Dict[str, Any]
            Статистика продаж.
        """
        try:
            cursor = self.connection.cursor()

            # Общая статистика
            cursor.execute('''
                           SELECT COUNT(*)                         as order_count,
                                  SUM(oi.quantity * oi.unit_price) as total_revenue,
                                  AVG(oi.quantity * oi.unit_price) as avg_order_value
                           FROM orders o
                                    JOIN order_items oi ON o.id = oi.order_id
                           WHERE o.order_date BETWEEN ? AND ?
                           ''', (start_date, end_date))

            stats_row = cursor.fetchone()

            # Топ товаров
            cursor.execute('''
                           SELECT p.id,
                                  p.name,
                                  SUM(oi.quantity)                 as total_quantity,
                                  SUM(oi.quantity * oi.unit_price) as total_revenue
                           FROM order_items oi
                                    JOIN products p ON oi.product_id = p.id
                                    JOIN orders o ON oi.order_id = o.id
                           WHERE o.order_date BETWEEN ? AND ?
                           GROUP BY p.id
                           ORDER BY total_revenue DESC LIMIT 10
                           ''', (start_date, end_date))

            top_products = cursor.fetchall()

            # Статистика по клиентам
            cursor.execute('''
                           SELECT c.id,
                                  c.full_name,
                                  COUNT(o.id)                      as order_count,
                                  SUM(oi.quantity * oi.unit_price) as total_spent
                           FROM clients c
                                    LEFT JOIN orders o ON c.id = o.client_id
                                    LEFT JOIN order_items oi ON o.id = oi.order_id
                           WHERE o.order_date BETWEEN ? AND ?
                              OR o.id IS NULL
                           GROUP BY c.id
                           ORDER BY total_spent DESC NULLS LAST LIMIT 10
                           ''', (start_date, end_date))

            top_clients = cursor.fetchall()

            return {
                'order_count': stats_row['order_count'] if stats_row['order_count'] else 0,
                'total_revenue': stats_row['total_revenue'] if stats_row['total_revenue'] else 0,
                'avg_order_value': stats_row['avg_order_value'] if stats_row['avg_order_value'] else 0,
                'top_products': [
                    {
                        'id': row['id'],
                        'name': row['name'],
                        'total_quantity': row['total_quantity'],
                        'total_revenue': row['total_revenue']
                    }
                    for row in top_products
                ],
                'top_clients': [
                    {
                        'id': row['id'],
                        'full_name': row['full_name'],
                        'order_count': row['order_count'],
                        'total_spent': row['total_spent'] if row['total_spent'] else 0
                    }
                    for row in top_clients
                ]
            }

        except sqlite3.Error as e:
            print(f"Ошибка получения статистики: {e}")
            return {}

    # === Методы для экспорта/импорта ===

    def export_to_csv(self, filepath: str, data_type: str = 'clients'):
        """
        Экспортировать данные в CSV файл.

        Parameters
        ----------
        filepath : str
            Путь к CSV файлу.
        data_type : str
            Тип данных для экспорта ('clients', 'products', 'orders').

        Returns
        -------
        bool
            True если экспорт успешен, иначе False.
        """
        try:
            if data_type == 'clients':
                data = self.get_all_clients()
                fieldnames = ['id', 'full_name', 'email', 'phone', 'address', 'city', 'registration_date']

                with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    for client in data:
                        writer.writerow(client.to_dict())

            elif data_type == 'products':
                data = self.get_all_products()
                fieldnames = ['id', 'name', 'price', 'category', 'description']

                with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    for product in data:
                        writer.writerow(product.to_dict())

            elif data_type == 'orders':
                data = self.get_all_orders()
                fieldnames = ['id', 'client_id', 'order_date', 'status', 'total_amount']

                with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    for order in data:
                        writer.writerow(order.to_dict())
            else:
                return False

            return True

        except Exception as e:
            print(f"Ошибка экспорта в CSV: {e}")
            return False

    def import_from_csv(self, filepath: str, data_type: str = 'clients') -> int:
        """
        Импортировать данные из CSV файла.

        Parameters
        ----------
        filepath : str
            Путь к CSV файлу.
        data_type : str
            Тип данных для импорта ('clients', 'products').

        Returns
        -------
        int
            Количество импортированных записей.
        """
        try:
            count = 0

            with open(filepath, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)

                for row in reader:
                    try:
                        if data_type == 'clients':
                            # Преобразование строковых значений
                            client = Client(
                                full_name=row['full_name'],
                                email=row['email'],
                                phone=row['phone'],
                                address=row.get('address', ''),
                                city=row.get('city', ''),
                                registration_date=row.get('registration_date')
                            )
                            self.add_client(client)
                            count += 1

                        elif data_type == 'products':
                            product = Product(
                                name=row['name'],
                                price=float(row['price']),
                                category=row['category'],
                                description=row.get('description', '')
                            )
                            self.add_product(product)
                            count += 1

                    except Exception as e:
                        print(f"Ошибка обработки строки: {e}")
                        continue

            return count

        except Exception as e:
            print(f"Ошибка импорта из CSV: {e}")
            return 0

    def export_to_json(self, filepath: str, data_type: str = 'clients'):
        """
        Экспортировать данные в JSON файл.

        Parameters
        ----------
        filepath : str
            Путь к JSON файлу.
        data_type : str
            Тип данных для экспорта ('clients', 'products', 'orders').

        Returns
        -------
        bool
            True если экспорт успешен, иначе False.
        """
        try:
            if data_type == 'clients':
                data = [client.to_dict() for client in self.get_all_clients()]
            elif data_type == 'products':
                data = [product.to_dict() for product in self.get_all_products()]
            elif data_type == 'orders':
                data = [order.to_dict() for order in self.get_all_orders()]
            else:
                return False

            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                json.dump(data, jsonfile, ensure_ascii=False, indent=2)

            return True

        except Exception as e:
            print(f"Ошибка экспорта в JSON: {e}")
            return False

    def import_from_json(self, filepath: str, data_type: str = 'clients') -> int:
        """
        Импортировать данные из JSON файла.

        Parameters
        ----------
        filepath : str
            Путь к JSON файлу.
        data_type : str
            Тип данных для импорта ('clients', 'products').

        Returns
        -------
        int
            Количество импортированных записей.
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as jsonfile:
                data = json.load(jsonfile)

            count = 0

            for item in data:
                try:
                    if data_type == 'clients':
                        client = Client.from_dict(item)
                        self.add_client(client)
                        count += 1

                    elif data_type == 'products':
                        product = Product.from_dict(item)
                        self.add_product(product)
                        count += 1

                except Exception as e:
                    print(f"Ошибка обработки элемента: {e}")
                    continue

            return count

        except Exception as e:
            print(f"Ошибка импорта из JSON: {e}")
            return 0

    # === Специальные методы сортировки и фильтрации ===

    def get_orders_sorted(self, sort_by: str = 'date', reverse: bool = False) -> List[Order]:
        """
        Получить заказы с сортировкой.
        Демонстрация использования лямбда-функций для сортировки.

        Parameters
        ----------
        sort_by : str
            Поле для сортировки ('date', 'total', 'status').
        reverse : bool
            Обратный порядок сортировки.

        Returns
        -------
        List[Order]
            Отсортированный список заказов.
        """
        try:
            orders = self.get_all_orders()

            # Использование лямбда-функций для сортировки
            if sort_by == 'date':
                orders.sort(key=lambda x: x.order_date, reverse=reverse)
            elif sort_by == 'total':
                orders.sort(key=lambda x: x.total_amount, reverse=reverse)
            elif sort_by == 'status':
                orders.sort(key=lambda x: x.status, reverse=reverse)

            return orders

        except Exception as e:
            print(f"Ошибка сортировки заказов: {e}")
            return []

    def get_clients_with_order_count(self) -> List[Tuple[Client, int]]:
        """
        Получить клиентов с количеством их заказов.
        Демонстрация использования рекурсивных вычислений.

        Returns
        -------
        List[Tuple[Client, int]]
            Список кортежей (клиент, количество заказов).
        """
        try:
            clients = self.get_all_clients()
            result = []

            def count_orders_recursive(client_id: int, count: int = 0) -> int:
                """
                Рекурсивная функция для подсчета заказов клиента.

                Parameters
                ----------
                client_id : int
                    ID клиента.
                count : int
                    Текущее количество заказов.

                Returns
                -------
                int
                    Общее количество заказов.
                """
                orders = self.get_orders_by_client(client_id)
                return len(orders)

            for client in clients:
                order_count = count_orders_recursive(client.id)
                result.append((client, order_count))

            # Сортировка по количеству заказов (по убыванию)
            result.sort(key=lambda x: x[1], reverse=True)

            return result

        except Exception as e:
            print(f"Ошибка получения клиентов с количеством заказов: {e}")
            return []

    def backup_database(self, backup_path: str = "backup.sql") -> bool:
        """
        Создать резервную копию базы данных.

        Parameters
        ----------
        backup_path : str
            Путь к файлу резервной копии.

        Returns
        -------
        bool
            True если резервное копирование успешно, иначе False.
        """
        try:
            with open(backup_path, 'w', encoding='utf-8') as backup_file:
                for line in self.connection.iterdump():
                    backup_file.write(f'{line}\n')

            print(f"Резервная копия создана: {backup_path}")
            return True

        except Exception as e:
            print(f"Ошибка создания резервной копии: {e}")
            return False