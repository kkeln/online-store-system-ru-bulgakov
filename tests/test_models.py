"""
Модуль тестирования для models.py.
"""

import unittest
import sys
import os

# Добавляем путь к родительской директории для импорта модулей
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import (
    Validator, Product, Client, Order, OrderItem,
    ClientProcessor, OrderProcessor, process_entities
)


class TestValidator(unittest.TestCase):
    """Тестирование класса Validator."""

    def test_validate_email(self):
        """Тестирование валидации email."""
        # Корректные email
        self.assertTrue(Validator.validate_email("test@example.com"))
        self.assertTrue(Validator.validate_email("user.name@domain.co.uk"))
        self.assertTrue(Validator.validate_email("user+tag@example.org"))

        # Некорректные email
        self.assertFalse(Validator.validate_email("invalid-email"))
        self.assertFalse(Validator.validate_email("user@.com"))
        self.assertFalse(Validator.validate_email("@example.com"))

    def test_validate_phone(self):
        """Тестирование валидации телефона."""
        # Корректные номера (российские)
        self.assertTrue(Validator.validate_phone("+79161234567"))
        self.assertTrue(Validator.validate_phone("89161234567"))
        self.assertTrue(Validator.validate_phone("+7 (916) 123-45-67"))
        self.assertTrue(Validator.validate_phone("8-916-123-45-67"))

        # Некорректные номера
        self.assertFalse(Validator.validate_phone("12345"))
        self.assertFalse(Validator.validate_phone("+791612345678"))  # Слишком длинный
        self.assertFalse(Validator.validate_phone("+19161234567"))  # Не российский

    def test_validate_date(self):
        """Тестирование валидации даты."""
        # Корректные даты
        self.assertTrue(Validator.validate_date("2024-01-01"))
        self.assertTrue(Validator.validate_date("2024-12-31"))
        self.assertTrue(Validator.validate_date("2020-02-29"))  # Високосный год

        # Некорректные даты
        self.assertFalse(Validator.validate_date("01-01-2024"))  # Неправильный формат
        self.assertFalse(Validator.validate_date("2024-13-01"))  # Несуществующий месяц
        self.assertFalse(Validator.validate_date("2024-02-30"))  # Несуществующий день


class TestProduct(unittest.TestCase):
    """Тестирование класса Product."""

    def setUp(self):
        """Настройка тестового продукта."""
        self.product = Product(
            id=1,
            name="Тестовый продукт",
            price=100.50,
            category="Тест",
            description="Описание тестового продукта"
        )

    def test_initialization(self):
        """Тестирование инициализации продукта."""
        self.assertEqual(self.product.id, 1)
        self.assertEqual(self.product.name, "Тестовый продукт")
        self.assertEqual(self.product.price, 100.50)
        self.assertEqual(self.product.category, "Тест")
        self.assertEqual(self.product.description, "Описание тестового продукта")

    def test_to_dict(self):
        """Тестирование преобразования в словарь."""
        expected_dict = {
            'id': 1,
            'name': "Тестовый продукт",
            'price': 100.50,
            'category': "Тест",
            'description': "Описание тестового продукта"
        }
        self.assertEqual(self.product.to_dict(), expected_dict)

    def test_from_dict(self):
        """Тестирование создания из словаря."""
        data = {
            'id': 2,
            'name': "Новый продукт",
            'price': 200.75,
            'category': "Новая категория",
            'description': "Новое описание"
        }

        product = Product.from_dict(data)

        self.assertEqual(product.id, 2)
        self.assertEqual(product.name, "Новый продукт")
        self.assertEqual(product.price, 200.75)
        self.assertEqual(product.category, "Новая категория")
        self.assertEqual(product.description, "Новое описание")

    def test_str_representation(self):
        """Тестирование строкового представления."""
        expected_str = "Product(id=1, name=Тестовый продукт, price=100.5)"
        self.assertEqual(str(self.product), expected_str)


class TestClient(unittest.TestCase):
    """Тестирование класса Client."""

    def setUp(self):
        """Настройка тестового клиента."""
        self.client = Client(
            id=1,
            full_name="Иван Иванов",
            email="ivan@example.com",
            phone="+79161234567",
            address="ул. Тестовая, д. 1",
            city="Москва",
            registration_date="2024-01-01"
        )

    def test_initialization(self):
        """Тестирование инициализации клиента."""
        self.assertEqual(self.client.id, 1)
        self.assertEqual(self.client.full_name, "Иван Иванов")
        self.assertEqual(self.client.email, "ivan@example.com")
        self.assertEqual(self.client.phone, "+79161234567")
        self.assertEqual(self.client.address, "ул. Тестовая, д. 1")
        self.assertEqual(self.client.city, "Москва")
        self.assertEqual(self.client.registration_date, "2024-01-01")

    def test_invalid_email(self):
        """Тестирование инициализации с некорректным email."""
        with self.assertRaises(ValueError):
            Client(
                full_name="Тест",
                email="invalid-email",
                phone="+79161234567"
            )

    def test_invalid_phone(self):
        """Тестирование инициализации с некорректным телефоном."""
        with self.assertRaises(ValueError):
            Client(
                full_name="Тест",
                email="test@example.com",
                phone="12345"
            )

    def test_to_dict(self):
        """Тестирование преобразования в словарь."""
        expected_dict = {
            'id': 1,
            'full_name': "Иван Иванов",
            'email': "ivan@example.com",
            'phone': "+79161234567",
            'address': "ул. Тестовая, д. 1",
            'city': "Москва",
            'registration_date': "2024-01-01"
        }
        self.assertEqual(self.client.to_dict(), expected_dict)

    def test_from_dict(self):
        """Тестирование создания из словаря."""
        data = {
            'id': 2,
            'full_name': "Петр Петров",
            'email': "petr@example.com",
            'phone': "+79169876543",
            'address': "ул. Другая, д. 2",
            'city': "Санкт-Петербург",
            'registration_date': "2024-02-01"
        }

        client = Client.from_dict(data)

        self.assertEqual(client.id, 2)
        self.assertEqual(client.full_name, "Петр Петров")
        self.assertEqual(client.email, "petr@example.com")
        self.assertEqual(client.phone, "+79169876543")
        self.assertEqual(client.address, "ул. Другая, д. 2")
        self.assertEqual(client.city, "Санкт-Петербург")
        self.assertEqual(client.registration_date, "2024-02-01")

    def test_str_representation(self):
        """Тестирование строкового представления."""
        expected_str = "Client(id=1, name=Иван Иванов, email=ivan@example.com)"
        self.assertEqual(str(self.client), expected_str)


class TestOrderItem(unittest.TestCase):
    """Тестирование класса OrderItem."""

    def setUp(self):
        """Настройка тестового элемента заказа."""
        self.order_item = OrderItem(
            product_id=1,
            quantity=3,
            unit_price=100.50
        )

    def test_initialization(self):
        """Тестирование инициализации элемента заказа."""
        self.assertEqual(self.order_item.product_id, 1)
        self.assertEqual(self.order_item.quantity, 3)
        self.assertEqual(self.order_item.unit_price, 100.50)

    def test_total_price(self):
        """Тестирование вычисления общей стоимости."""
        expected_total = 3 * 100.50
        self.assertEqual(self.order_item.total_price, expected_total)

    def test_to_dict(self):
        """Тестирование преобразования в словарь."""
        expected_dict = {
            'product_id': 1,
            'quantity': 3,
            'unit_price': 100.50,
            'total_price': 301.50
        }
        self.assertEqual(self.order_item.to_dict(), expected_dict)

    def test_from_dict(self):
        """Тестирование создания из словаря."""
        data = {
            'product_id': 2,
            'quantity': 5,
            'unit_price': 50.25
        }

        order_item = OrderItem.from_dict(data)

        self.assertEqual(order_item.product_id, 2)
        self.assertEqual(order_item.quantity, 5)
        self.assertEqual(order_item.unit_price, 50.25)
        self.assertEqual(order_item.total_price, 251.25)


class TestOrder(unittest.TestCase):
    """Тестирование класса Order."""

    def setUp(self):
        """Настройка тестового заказа."""
        self.order = Order(
            id=1,
            client_id=1,
            order_date="2024-01-01",
            status="новый"
        )

        # Добавление элементов заказа
        self.order.add_item(OrderItem(product_id=1, quantity=2, unit_price=100.50))
        self.order.add_item(OrderItem(product_id=2, quantity=1, unit_price=200.00))

    def test_initialization(self):
        """Тестирование инициализации заказа."""
        self.assertEqual(self.order.id, 1)
        self.assertEqual(self.order.client_id, 1)
        self.assertEqual(self.order.order_date, "2024-01-01")
        self.assertEqual(self.order.status, "новый")
        self.assertEqual(len(self.order.items), 2)

    def test_invalid_date(self):
        """Тестирование инициализации с некорректной датой."""
        with self.assertRaises(ValueError):
            Order(
                client_id=1,
                order_date="2024-13-01"
            )

    def test_total_amount(self):
        """Тестирование вычисления общей суммы заказа."""
        expected_total = (2 * 100.50) + (1 * 200.00)
        self.assertEqual(self.order.total_amount, expected_total)

    def test_item_count(self):
        """Тестирование вычисления общего количества товаров."""
        expected_count = 2 + 1
        self.assertEqual(self.order.item_count, expected_count)

    def test_add_remove_item(self):
        """Тестирование добавления и удаления элементов заказа."""
        # Добавление нового элемента
        new_item = OrderItem(product_id=3, quantity=4, unit_price=50.00)
        self.order.add_item(new_item)

        self.assertEqual(len(self.order.items), 3)
        self.assertEqual(self.order.total_amount, (2 * 100.50) + 200.00 + (4 * 50.00))

        # Удаление элемента
        removed = self.order.remove_item(2)
        self.assertTrue(removed)
        self.assertEqual(len(self.order.items), 2)

        # Попытка удаления несуществующего элемента
        removed = self.order.remove_item(999)
        self.assertFalse(removed)

    def test_status_setter(self):
        """Тестирование установки статуса."""
        self.order.status = "в обработке"
        self.assertEqual(self.order.status, "в обработке")

    def test_to_dict(self):
        """Тестирование преобразования в словарь."""
        order_dict = self.order.to_dict()

        self.assertEqual(order_dict['id'], 1)
        self.assertEqual(order_dict['client_id'], 1)
        self.assertEqual(order_dict['order_date'], "2024-01-01")
        self.assertEqual(order_dict['status'], "новый")
        self.assertEqual(order_dict['total_amount'], (2 * 100.50) + 200.00)
        self.assertEqual(order_dict['item_count'], 3)
        self.assertEqual(len(order_dict['items']), 2)

    def test_from_dict(self):
        """Тестирование создания из словаря."""
        data = {
            'id': 2,
            'client_id': 2,
            'order_date': "2024-02-01",
            'status': "доставлен",
            'items': [
                {
                    'product_id': 3,
                    'quantity': 1,
                    'unit_price': 300.00
                }
            ]
        }

        order = Order.from_dict(data)

        self.assertEqual(order.id, 2)
        self.assertEqual(order.client_id, 2)
        self.assertEqual(order.order_date, "2024-02-01")
        self.assertEqual(order.status, "доставлен")
        self.assertEqual(len(order.items), 1)
        self.assertEqual(order.total_amount, 300.00)

    def test_str_representation(self):
        """Тестирование строкового представления."""
        expected_str = "Order(id=1, client_id=1, date=2024-01-01, total=401.0)"
        self.assertEqual(str(self.order), expected_str)


class TestPolymorphism(unittest.TestCase):
    """Тестирование полиморфизма."""

    def setUp(self):
        """Настройка тестовых данных."""
        self.client = Client(
            id=1,
            full_name="Иван Иванов",
            email="ivan@example.com",
            phone="+79161234567"
        )

        self.order = Order(
            id=1,
            client_id=1,
            order_date="2024-01-01",
            status="новый"
        )

        self.client_processor = ClientProcessor()
        self.order_processor = OrderProcessor()

    def test_client_processor(self):
        """Тестирование обработчика клиентов."""
        # Обработка клиента
        result = self.client_processor.process(self.client)
        expected = "Обработка клиента: Иван Иванов, Email: ivan@example.com"
        self.assertEqual(result, expected)

        # Попытка обработки заказа обработчиком клиентов
        result = self.client_processor.process(self.order)
        self.assertEqual(result, "Неверный тип сущности для обработчика клиентов")

    def test_order_processor(self):
        """Тестирование обработчика заказов."""
        # Обработка заказа
        result = self.order_processor.process(self.order)
        expected = "Обработка заказа: #1, Сумма: 0.0, Статус: новый"
        self.assertEqual(result, expected)

        # Попытка обработки клиента обработчиком заказов
        result = self.order_processor.process(self.client)
        self.assertEqual(result, "Неверный тип сущности для обработчика заказов")

    def test_process_entities(self):
        """Тестирование функции обработки сущностей."""
        entities = [self.client, self.order]

        # Обработка клиентским процессором
        results = process_entities(entities, self.client_processor)
        expected_results = [
            "Обработка клиента: Иван Иванов, Email: ivan@example.com",
            "Неверный тип сущности для обработчика клиентов"
        ]
        self.assertEqual(results, expected_results)

        # Обработка заказным процессором
        results = process_entities(entities, self.order_processor)
        expected_results = [
            "Неверный тип сущности для обработчика заказов",
            "Обработка заказа: #1, Сумма: 0.0, Статус: новый"
        ]
        self.assertEqual(results, expected_results)


if __name__ == '__main__':
    unittest.main()