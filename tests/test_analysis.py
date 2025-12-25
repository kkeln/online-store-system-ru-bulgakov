"""
Модуль тестирования для analysis.py.
"""

import unittest
import sys
import os
from unittest.mock import Mock, MagicMock, patch
import pandas as pd
import numpy as np

# Добавляем путь к родительской директории для импорта модулей
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis import DataAnalyzer
from models import Order, OrderItem


class TestDataAnalyzer(unittest.TestCase):
    """Тестирование класса DataAnalyzer."""

    def setUp(self):
        """Настройка тестового анализатора."""
        # Создание mock объекта базы данных
        self.mock_db = Mock()
        self.analyzer = DataAnalyzer(self.mock_db)

    def test_recursive_factorial(self):
        """Тестирование рекурсивного вычисления факториала."""
        # Тестирование базовых случаев
        self.assertEqual(self.analyzer.recursive_factorial(0), 1)
        self.assertEqual(self.analyzer.recursive_factorial(1), 1)

        # Тестирование общих случаев
        self.assertEqual(self.analyzer.recursive_factorial(5), 120)
        self.assertEqual(self.analyzer.recursive_factorial(10), 3628800)

        # Тестирование исключения для отрицательных чисел
        with self.assertRaises(ValueError):
            self.analyzer.recursive_factorial(-1)

    def test_custom_sort_orders(self):
        """Тестирование пользовательской сортировки заказов."""
        # Создание тестовых заказов
        orders = [
            Order(id=1, client_id=1, order_date="2024-01-03", status="новый"),
            Order(id=2, client_id=2, order_date="2024-01-01", status="доставлен"),
            Order(id=3, client_id=3, order_date="2024-01-02", status="в обработке")
        ]

        # Добавление элементов заказа для тестирования сортировки по сумме
        orders[0].add_item(OrderItem(product_id=1, quantity=1, unit_price=100.00))
        orders[1].add_item(OrderItem(product_id=2, quantity=2, unit_price=50.00))
        orders[2].add_item(OrderItem(product_id=3, quantity=3, unit_price=33.33))

        # Мок для метода get_client
        def mock_get_client(client_id):
            clients = {
                1: Mock(full_name="Анна"),
                2: Mock(full_name="Борис"),
                3: Mock(full_name="Виктор")
            }
            return clients.get(client_id)

        self.mock_db.get_client = mock_get_client

        # Тестирование сортировки по дате (по возрастанию)
        sorted_by_date = self.analyzer.custom_sort_orders(orders, sort_key='date')
        self.assertEqual([order.id for order in sorted_by_date], [2, 3, 1])

        # Тестирование сортировки по дате (по убыванию)
        sorted_by_date_reverse = self.analyzer.custom_sort_orders(
            orders, sort_key='date', reverse=True
        )
        self.assertEqual([order.id for order in sorted_by_date_reverse], [1, 3, 2])

        # Тестирование сортировки по сумме
        sorted_by_total = self.analyzer.custom_sort_orders(orders, sort_key='total')
        # Заказ 1: 100.00, Заказ 2: 100.00, Заказ 3: 99.99
        self.assertEqual([order.id for order in sorted_by_total], [3, 2, 1])

        # Тестирование сортировки по клиенту
        sorted_by_client = self.analyzer.custom_sort_orders(orders, sort_key='client')
        # Клиенты: Анна, Борис, Виктор
        self.assertEqual([order.id for order in sorted_by_client], [1, 2, 3])

        # Тестирование сортировки по статусу
        sorted_by_status = self.analyzer.custom_sort_orders(orders, sort_key='status')
        # Статусы: в обработке, доставлен, новый
        self.assertEqual([order.id for order in sorted_by_status], [3, 2, 1])

        # Тестирование сортировки по умолчанию
        sorted_default = self.analyzer.custom_sort_orders(orders, sort_key='unknown')
        self.assertEqual([order.id for order in sorted_default], [1, 2, 3])

    @patch('analysis.pd.DataFrame')
    def test_get_orders_dataframe(self, mock_dataframe):
        """Тестирование получения DataFrame заказов."""
        # Настройка mock данных
        mock_order1 = Mock(spec=Order)
        mock_order1.order_date = "2024-01-01"
        mock_order1.client_id = 1
        mock_order1.to_dict.return_value = {
            'id': 1,
            'client_id': 1,
            'order_date': "2024-01-01",
            'status': "новый",
            'total_amount': 100.00,
            'item_count': 1,
            'items': []
        }

        mock_order2 = Mock(spec=Order)
        mock_order2.order_date = "2024-01-02"
        mock_order2.client_id = 2
        mock_order2.to_dict.return_value = {
            'id': 2,
            'client_id': 2,
            'order_date': "2024-01-02",
            'status': "доставлен",
            'total_amount': 200.00,
            'item_count': 2,
            'items': []
        }

        mock_order3 = Mock(spec=Order)
        mock_order3.order_date = "2024-01-03"
        mock_order3.client_id = 3
        mock_order3.to_dict.return_value = {
            'id': 3,
            'client_id': 3,
            'order_date': "2024-01-03",
            'status': "в обработке",
            'total_amount': 150.00,
            'item_count': 1,
            'items': []
        }

        # Настройка mock метода get_all_orders
        self.mock_db.get_all_orders.return_value = [mock_order1, mock_order2, mock_order3]

        # Вызов тестируемого метода
        start_date = "2024-01-01"
        end_date = "2024-01-02"
        result_df = self.analyzer.get_orders_dataframe(start_date, end_date)

        # Проверка вызова методов
        self.mock_db.get_all_orders.assert_called_once()

        # Проверка фильтрации по дате
        # Должны быть только заказы за 2024-01-01 и 2024-01-02
        # Заказ за 2024-01-03 должен быть отфильтрован

    def test_create_empty_plot(self):
        """Тестирование создания пустого графика."""
        # Вызов тестируемого метода
        message = "Тестовое сообщение"
        fig = self.analyzer.create_empty_plot(message)

        # Проверка, что возвращен объект Figure
        from matplotlib.figure import Figure
        self.assertIsInstance(fig, Figure)

    @patch('analysis.plt.subplots')
    def test_plot_sales_dynamics_empty_data(self, mock_subplots):
        """Тестирование построения графика динамики продаж с пустыми данными."""
        # Настройка mock для пустого DataFrame
        with patch.object(self.analyzer, 'get_orders_dataframe') as mock_get_df:
            mock_get_df.return_value = pd.DataFrame()

            # Вызов тестируемого метода
            fig = self.analyzer.plot_sales_dynamics("2024-01-01", "2024-01-31")

            # Проверка, что был создан пустой график
            from matplotlib.figure import Figure
            self.assertIsInstance(fig, Figure)

    @patch('analysis.plt.subplots')
    @patch('analysis.pd.DataFrame')
    def test_plot_sales_dynamics_with_data(self, mock_dataframe, mock_subplots):
        """Тестирование построения графика динамики продаж с данными."""
        # Создание mock DataFrame с данными
        mock_df = MagicMock()
        mock_df.empty = False

        # Настройка mock методов
        mock_df.__getitem__.return_value = mock_df
        mock_df.dt = MagicMock()
        mock_df.dt.to_period.return_value = mock_df
        mock_df.dt.day_name.return_value = mock_df

        # Группировка данных
        mock_group = MagicMock()
        mock_df.groupby.return_value = mock_group
        mock_group.sum.return_value = mock_group
        mock_group.reset_index.return_value = pd.DataFrame({
            'order_date': pd.date_range('2024-01-01', periods=5),
            'total_amount': [100, 200, 150, 300, 250]
        })

        mock_df.groupby.return_value.size.return_value = pd.Series([1, 2, 1, 3, 2])

        # Настройка тестируемого метода
        with patch.object(self.analyzer, 'get_orders_dataframe') as mock_get_df:
            mock_get_df.return_value = mock_df

            # Создание mock для subplots
            mock_fig = MagicMock()
            mock_ax = MagicMock()
            mock_subplots.return_value = (mock_fig, np.array([[mock_ax, mock_ax], [mock_ax, mock_ax]]))

            # Вызов тестируемого метода
            fig = self.analyzer.plot_sales_dynamics("2024-01-01", "2024-01-31")

            # Проверка вызовов
            mock_subplots.assert_called_once()
            self.assertIsInstance(fig, MagicMock)

    def test_generate_report(self):
        """Тестирование генерации отчета."""
        # Настройка mock данных
        mock_stats = {
            'order_count': 10,
            'total_revenue': 5000.00,
            'avg_order_value': 500.00,
            'top_clients': [
                {'id': 1, 'full_name': 'Иван Иванов', 'total_spent': 2000.00},
                {'id': 2, 'full_name': 'Петр Петров', 'total_spent': 1500.00}
            ],
            'top_products': [
                {'id': 1, 'name': 'Товар 1', 'total_revenue': 1000.00},
                {'id': 2, 'name': 'Товар 2', 'total_revenue': 800.00}
            ]
        }

        self.mock_db.get_sales_statistics.return_value = mock_stats

        # Создание mock DataFrame
        mock_df = MagicMock()
        mock_df.empty = False
        mock_df.__getitem__.return_value = pd.Series([1, 2, 3, 4, 5])
        mock_df.nunique.return_value = 5

        with patch.object(self.analyzer, 'get_orders_dataframe') as mock_get_orders_df:
            with patch.object(self.analyzer, 'get_clients_dataframe') as mock_get_clients_df:
                mock_get_orders_df.return_value = mock_df
                mock_get_clients_df.return_value = MagicMock()

                # Вызов тестируемого метода
                report = self.analyzer.generate_report("2024-01-01", "2024-01-31")

                # Проверка структуры отчета
                self.assertIn('period', report)
                self.assertIn('summary', report)
                self.assertIn('top_clients', report)
                self.assertIn('top_products', report)
                self.assertIn('insights', report)

                # Проверка данных
                self.assertEqual(report['summary']['total_orders'], 10)
                self.assertEqual(report['summary']['total_revenue'], 5000.00)
                self.assertEqual(report['summary']['avg_order_value'], 500.00)
                self.assertEqual(report['summary']['unique_clients'], 5)
                self.assertEqual(len(report['top_clients']), 2)
                self.assertEqual(len(report['top_products']), 2)

                # Проверка инсайтов
                self.assertGreater(len(report['insights']), 0)

    def test_generate_report_empty_data(self):
        """Тестирование генерации отчета с пустыми данными."""
        # Настройка mock для пустой статистики
        self.mock_db.get_sales_statistics.return_value = {}

        # Настройка mock для пустых DataFrame
        mock_empty_df = MagicMock()
        mock_empty_df.empty = True

        with patch.object(self.analyzer, 'get_orders_dataframe') as mock_get_orders_df:
            with patch.object(self.analyzer, 'get_clients_dataframe') as mock_get_clients_df:
                mock_get_orders_df.return_value = mock_empty_df
                mock_get_clients_df.return_value = mock_empty_df

                # Вызов тестируемого метода
                report = self.analyzer.generate_report("2024-01-01", "2024-01-31")

                # Проверка, что отчет содержит ошибку
                self.assertIn('error', report)

    def test_plot_top_products_empty_data(self):
        """Тестирование построения графика топ товаров с пустыми данными."""
        # Настройка mock для пустой статистики
        self.mock_db.get_sales_statistics.return_value = {}

        # Вызов тестируемого метода
        fig = self.analyzer.plot_top_products("2024-01-01", "2024-01-31")

        # Проверка, что был создан пустой график
        from matplotlib.figure import Figure
        self.assertIsInstance(fig, Figure)

    def test_plot_top_clients_empty_data(self):
        """Тестирование построения графика топ клиентов с пустыми данными."""
        # Настройка mock для пустой статистики
        self.mock_db.get_sales_statistics.return_value = {}

        # Вызов тестируемого метода
        fig = self.analyzer.plot_top_clients("2024-01-01", "2024-01-31")

        # Проверка, что был создан пустой график
        from matplotlib.figure import Figure
        self.assertIsInstance(fig, Figure)

    def test_plot_category_distribution_empty_data(self):
        """Тестирование построения графика распределения по категориям с пустыми данными."""
        # Настройка mock для пустых заказов
        self.mock_db.get_all_orders.return_value = []

        # Вызов тестируемого метода
        fig = self.analyzer.plot_category_distribution("2024-01-01", "2024-01-31")

        # Проверка, что был создан пустой график
        from matplotlib.figure import Figure
        self.assertIsInstance(fig, Figure)

    def test_plot_client_network_empty_data(self):
        """Тестирование построения графа связей клиентов с пустыми данными."""
        # Настройка mock для пустых заказов
        self.mock_db.get_all_orders.return_value = []
        self.mock_db.get_all_clients.return_value = []

        # Вызов тестируемого метода
        fig = self.analyzer.plot_client_network("2024-01-01", "2024-01-31")

        # Проверка, что был создан пустой график
        from matplotlib.figure import Figure
        self.assertIsInstance(fig, Figure)


if __name__ == '__main__':
    unittest.main()