"""
Модуль для анализа и визуализации данных.
Использует pandas, matplotlib, seaborn и networkx для анализа данных.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

from models import Client, Product, Order
from db import Database


class DataAnalyzer:
    """Класс для анализа и визуализации данных."""

    def __init__(self, db: Database):
        """
        Инициализация анализатора данных.

        Parameters
        ----------
        db : Database
            Объект базы данных.
        """
        self.db = db
        self.setup_plot_style()

    def setup_plot_style(self):
        """Настройка стиля графиков."""
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")

        # Установка русского шрифта (если доступен)
        try:
            plt.rcParams['font.family'] = 'DejaVu Sans'
            plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
        except:
            pass

    def get_orders_dataframe(self, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Получить данные заказов в виде DataFrame.

        Parameters
        ----------
        start_date : str
            Начальная дата.
        end_date : str
            Конечная дата.

        Returns
        -------
        pd.DataFrame
            DataFrame с данными заказов.
        """
        try:
            # Получение всех заказов
            orders = self.db.get_all_orders()

            # Фильтрация по дате
            filtered_orders = []
            for order in orders:
                if start_date <= order.order_date <= end_date:
                    filtered_orders.append(order)

            # Преобразование в список словарей
            orders_data = []
            for order in filtered_orders:
                order_dict = order.to_dict()
                order_dict['client_id'] = order.client_id
                orders_data.append(order_dict)

            # Создание DataFrame
            df = pd.DataFrame(orders_data)

            if not df.empty:
                # Преобразование даты
                df['order_date'] = pd.to_datetime(df['order_date'])
                # Добавление столбцов для группировки
                df['year_month'] = df['order_date'].dt.to_period('M')
                df['year_week'] = df['order_date'].dt.to_period('W')
                df['day_of_week'] = df['order_date'].dt.day_name()

            return df

        except Exception as e:
            print(f"Ошибка получения данных заказов: {e}")
            return pd.DataFrame()

    def get_clients_dataframe(self) -> pd.DataFrame:
        """
        Получить данные клиентов в виде DataFrame.

        Returns
        -------
        pd.DataFrame
            DataFrame с данными клиентов.
        """
        try:
            clients = self.db.get_all_clients()
            clients_data = [client.to_dict() for client in clients]

            df = pd.DataFrame(clients_data)

            if not df.empty:
                df['registration_date'] = pd.to_datetime(df['registration_date'])

            return df

        except Exception as e:
            print(f"Ошибка получения данных клиентов: {e}")
            return pd.DataFrame()

    def get_products_dataframe(self) -> pd.DataFrame:
        """
        Получить данные товаров в виде DataFrame.

        Returns
        -------
        pd.DataFrame
            DataFrame с данными товаров.
        """
        try:
            products = self.db.get_all_products()
            products_data = [product.to_dict() for product in products]

            return pd.DataFrame(products_data)

        except Exception as e:
            print(f"Ошибка получения данных товаров: {e}")
            return pd.DataFrame()

    def plot_sales_dynamics(self, start_date: str, end_date: str) -> plt.Figure:
        """
        Построить график динамики продаж.

        Parameters
        ----------
        start_date : str
            Начальная дата.
        end_date : str
            Конечная дата.

        Returns
        -------
        plt.Figure
            Объект графика.
        """
        try:
            df = self.get_orders_dataframe(start_date, end_date)

            if df.empty:
                return self.create_empty_plot("Нет данных для отображения")

            # Группировка по дате
            daily_sales = df.groupby('order_date')['total_amount'].sum().reset_index()
            daily_sales['order_date'] = pd.to_datetime(daily_sales['order_date'])

            # Создание графика
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            fig.suptitle('Динамика продаж', fontsize=16, fontweight='bold')

            # 1. Динамика продаж по дням
            ax1 = axes[0, 0]
            ax1.plot(daily_sales['order_date'], daily_sales['total_amount'],
                     marker='o', linewidth=2, markersize=4)
            ax1.set_title('Продажи по дням')
            ax1.set_xlabel('Дата')
            ax1.set_ylabel('Сумма продаж (руб.)')
            ax1.grid(True, alpha=0.3)
            ax1.tick_params(axis='x', rotation=45)

            # 2. Продажи по дням недели
            ax2 = axes[0, 1]
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
                         'Friday', 'Saturday', 'Sunday']
            sales_by_day = df.groupby('day_of_week')['total_amount'].sum().reindex(day_order)
            ax2.bar(range(len(sales_by_day)), sales_by_day.values)
            ax2.set_title('Продажи по дням недели')
            ax2.set_xlabel('День недели')
            ax2.set_ylabel('Сумма продаж (руб.)')
            ax2.set_xticks(range(len(day_order)))
            ax2.set_xticklabels(['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'])
            ax2.grid(True, alpha=0.3, axis='y')

            # 3. Количество заказов по дням
            ax3 = axes[1, 0]
            orders_by_date = df.groupby('order_date').size().reset_index(name='order_count')
            orders_by_date['order_date'] = pd.to_datetime(orders_by_date['order_date'])
            ax3.bar(orders_by_date['order_date'], orders_by_date['order_count'])
            ax3.set_title('Количество заказов по дням')
            ax3.set_xlabel('Дата')
            ax3.set_ylabel('Количество заказов')
            ax3.grid(True, alpha=0.3, axis='y')
            ax3.tick_params(axis='x', rotation=45)

            # 4. Средний чек по дням недели
            ax4 = axes[1, 1]
            avg_check_by_day = df.groupby('day_of_week')['total_amount'].mean().reindex(day_order)
            ax4.bar(range(len(avg_check_by_day)), avg_check_by_day.values)
            ax4.set_title('Средний чек по дням недели')
            ax4.set_xlabel('День недели')
            ax4.set_ylabel('Средний чек (руб.)')
            ax4.set_xticks(range(len(day_order)))
            ax4.set_xticklabels(['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'])
            ax4.grid(True, alpha=0.3, axis='y')

            plt.tight_layout()
            return fig

        except Exception as e:
            print(f"Ошибка построения графика динамики продаж: {e}")
            return self.create_empty_plot(f"Ошибка: {str(e)}")

    def plot_top_products(self, start_date: str, end_date: str) -> plt.Figure:
        """
        Построить график топ товаров.

        Parameters
        ----------
        start_date : str
            Начальная дата.
        end_date : str
            Конечная дата.

        Returns
        -------
        plt.Figure
            Объект графика.
        """
        try:
            df = self.get_orders_dataframe(start_date, end_date)

            if df.empty:
                return self.create_empty_plot("Нет данных для отображения")

            # Получение статистики из БД
            stats = self.db.get_sales_statistics(start_date, end_date)
            top_products = stats.get('top_products', [])

            if not top_products:
                return self.create_empty_plot("Нет данных о товарах")

            # Создание DataFrame для топ товаров
            products_df = pd.DataFrame(top_products)

            # Создание графика
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            fig.suptitle('Анализ товаров', fontsize=16, fontweight='bold')

            # 1. Топ товаров по выручке
            ax1 = axes[0, 0]
            top_by_revenue = products_df.nlargest(10, 'total_revenue')
            ax1.barh(range(len(top_by_revenue)), top_by_revenue['total_revenue'].values)
            ax1.set_yticks(range(len(top_by_revenue)))
            ax1.set_yticklabels(top_by_revenue['name'].values)
            ax1.set_title('Топ товаров по выручке')
            ax1.set_xlabel('Выручка (руб.)')
            ax1.invert_yaxis()
            ax1.grid(True, alpha=0.3, axis='x')

            # 2. Топ товаров по количеству продаж
            ax2 = axes[0, 1]
            top_by_quantity = products_df.nlargest(10, 'total_quantity')
            ax2.barh(range(len(top_by_quantity)), top_by_quantity['total_quantity'].values)
            ax2.set_yticks(range(len(top_by_quantity)))
            ax2.set_yticklabels(top_by_quantity['name'].values)
            ax2.set_title('Топ товаров по количеству продаж')
            ax2.set_xlabel('Количество проданных единиц')
            ax2.invert_yaxis()
            ax2.grid(True, alpha=0.3, axis='x')

            # 3. Распределение товаров по выручке (круговая диаграмма)
            ax3 = axes[1, 0]
            top_5 = products_df.nlargest(5, 'total_revenue')
            other_revenue = products_df['total_revenue'].sum() - top_5['total_revenue'].sum()

            if other_revenue > 0:
                top_5 = pd.concat([
                    top_5,
                    pd.DataFrame([{'name': 'Остальные', 'total_revenue': other_revenue}])
                ])

            ax3.pie(top_5['total_revenue'], labels=top_5['name'], autopct='%1.1f%%')
            ax3.set_title('Распределение выручки по товарам')

            # 4. Соотношение цена/количество
            ax4 = axes[1, 1]

            # Получение данных о ценах товаров
            all_products = self.db.get_all_products()
            product_prices = {p.id: p.price for p in all_products}

            # Добавление цен в DataFrame
            products_df['price'] = products_df['id'].map(product_prices)

            # Создание scatter plot
            scatter = ax4.scatter(products_df['price'], products_df['total_quantity'],
                                  s=products_df['total_revenue'] / 100, alpha=0.6)

            ax4.set_title('Соотношение цена/количество')
            ax4.set_xlabel('Цена товара (руб.)')
            ax4.set_ylabel('Количество продаж')
            ax4.grid(True, alpha=0.3)

            # Добавление подписей для топ-5 товаров
            top_5_names = top_5.nlargest(5, 'total_revenue')['name'].values
            for _, row in products_df.iterrows():
                if row['name'] in top_5_names:
                    ax4.annotate(row['name'], (row['price'], row['total_quantity']),
                                 xytext=(5, 5), textcoords='offset points',
                                 fontsize=8, alpha=0.8)

            plt.tight_layout()
            return fig

        except Exception as e:
            print(f"Ошибка построения графика топ товаров: {e}")
            return self.create_empty_plot(f"Ошибка: {str(e)}")

    def plot_top_clients(self, start_date: str, end_date: str) -> plt.Figure:
        """
        Построить график топ клиентов.

        Parameters
        ----------
        start_date : str
            Начальная дата.
        end_date : str
            Конечная дата.

        Returns
        -------
        plt.Figure
            Объект графика.
        """
        try:
            # Получение статистики из БД
            stats = self.db.get_sales_statistics(start_date, end_date)
            top_clients = stats.get('top_clients', [])

            if not top_clients:
                return self.create_empty_plot("Нет данных о клиентах")

            # Создание DataFrame для топ клиентов
            clients_df = pd.DataFrame(top_clients)

            # Фильтрация клиентов с заказами
            clients_with_orders = clients_df[clients_df['order_count'] > 0]

            if clients_with_orders.empty:
                return self.create_empty_plot("Нет данных о заказах клиентов")

            # Создание графика
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            fig.suptitle('Анализ клиентов', fontsize=16, fontweight='bold')

            # 1. Топ клиентов по сумме покупок
            ax1 = axes[0, 0]
            top_by_spent = clients_with_orders.nlargest(10, 'total_spent')
            ax1.barh(range(len(top_by_spent)), top_by_spent['total_spent'].values)
            ax1.set_yticks(range(len(top_by_spent)))
            ax1.set_yticklabels(top_by_spent['full_name'].values)
            ax1.set_title('Топ клиентов по сумме покупок')
            ax1.set_xlabel('Сумма покупок (руб.)')
            ax1.invert_yaxis()
            ax1.grid(True, alpha=0.3, axis='x')

            # 2. Топ клиентов по количеству заказов
            ax2 = axes[0, 1]
            top_by_orders = clients_with_orders.nlargest(10, 'order_count')
            ax2.barh(range(len(top_by_orders)), top_by_orders['order_count'].values)
            ax2.set_yticks(range(len(top_by_orders)))
            ax2.set_yticklabels(top_by_orders['full_name'].values)
            ax2.set_title('Топ клиентов по количеству заказов')
            ax2.set_xlabel('Количество заказов')
            ax2.invert_yaxis()
            ax2.grid(True, alpha=0.3, axis='x')

            # 3. Распределение клиентов по сумме покупок
            ax3 = axes[1, 0]

            # Группировка по диапазонам сумм
            bins = [0, 1000, 5000, 10000, 50000, float('inf')]
            labels = ['<1k', '1k-5k', '5k-10k', '10k-50k', '>50k']

            clients_df['spent_range'] = pd.cut(clients_df['total_spent'], bins=bins, labels=labels)
            clients_by_range = clients_df.groupby('spent_range').size()

            ax3.bar(range(len(clients_by_range)), clients_by_range.values)
            ax3.set_xticks(range(len(labels)))
            ax3.set_xticklabels(labels)
            ax3.set_title('Распределение клиентов по сумме покупок')
            ax3.set_xlabel('Сумма покупок (руб.)')
            ax3.set_ylabel('Количество клиентов')
            ax3.grid(True, alpha=0.3, axis='y')

            # 4. Соотношение количество заказов/сумма покупок
            ax4 = axes[1, 1]

            scatter = ax4.scatter(clients_with_orders['order_count'],
                                  clients_with_orders['total_spent'],
                                  s=100, alpha=0.6)

            ax4.set_title('Соотношение заказов и суммы покупок')
            ax4.set_xlabel('Количество заказов')
            ax4.set_ylabel('Сумма покупок (руб.)')
            ax4.grid(True, alpha=0.3)

            # Добавление линии тренда
            if len(clients_with_orders) > 1:
                z = np.polyfit(clients_with_orders['order_count'],
                               clients_with_orders['total_spent'], 1)
                p = np.poly1d(z)
                ax4.plot(clients_with_orders['order_count'],
                         p(clients_with_orders['order_count']),
                         "r--", alpha=0.5)

            # Добавление подписей для топ-5 клиентов
            top_5_names = top_by_spent.head(5)['full_name'].values
            for _, row in clients_with_orders.iterrows():
                if row['full_name'] in top_5_names:
                    ax4.annotate(row['full_name'],
                                 (row['order_count'], row['total_spent']),
                                 xytext=(5, 5), textcoords='offset points',
                                 fontsize=8, alpha=0.8)

            plt.tight_layout()
            return fig

        except Exception as e:
            print(f"Ошибка построения графика топ клиентов: {e}")
            return self.create_empty_plot(f"Ошибка: {str(e)}")

    def plot_category_distribution(self, start_date: str, end_date: str) -> plt.Figure:
        """
        Построить график распределения по категориям товаров.

        Parameters
        ----------
        start_date : str
            Начальная дата.
        end_date : str
            Конечная дата.

        Returns
        -------
        plt.Figure
            Объект графика.
        """
        try:
            # Получение всех заказов за период
            orders = self.db.get_all_orders()
            filtered_orders = []
            for order in orders:
                if start_date <= order.order_date <= end_date:
                    filtered_orders.append(order)

            if not filtered_orders:
                return self.create_empty_plot("Нет данных о заказах")

            # Сбор данных по категориям
            category_stats = {}

            for order in filtered_orders:
                for item in order.items:
                    product = self.db.get_product(item.product_id)
                    if product:
                        category = product.category
                        revenue = item.total_price
                        quantity = item.quantity

                        if category not in category_stats:
                            category_stats[category] = {
                                'revenue': 0,
                                'quantity': 0,
                                'orders': set()
                            }

                        category_stats[category]['revenue'] += revenue
                        category_stats[category]['quantity'] += quantity
                        category_stats[category]['orders'].add(order.id)

            # Преобразование в DataFrame
            categories_data = []
            for category, stats in category_stats.items():
                categories_data.append({
                    'category': category,
                    'revenue': stats['revenue'],
                    'quantity': stats['quantity'],
                    'orders_count': len(stats['orders'])
                })

            if not categories_data:
                return self.create_empty_plot("Нет данных по категориям")

            categories_df = pd.DataFrame(categories_data)

            # Создание графика
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            fig.suptitle('Анализ по категориям товаров', fontsize=16, fontweight='bold')

            # 1. Выручка по категориям
            ax1 = axes[0, 0]
            categories_by_revenue = categories_df.sort_values('revenue', ascending=False)
            ax1.bar(range(len(categories_by_revenue)), categories_by_revenue['revenue'].values)
            ax1.set_xticks(range(len(categories_by_revenue)))
            ax1.set_xticklabels(categories_by_revenue['category'].values, rotation=45, ha='right')
            ax1.set_title('Выручка по категориям')
            ax1.set_ylabel('Выручка (руб.)')
            ax1.grid(True, alpha=0.3, axis='y')

            # 2. Количество продаж по категориям
            ax2 = axes[0, 1]
            categories_by_quantity = categories_df.sort_values('quantity', ascending=False)
            ax2.bar(range(len(categories_by_quantity)), categories_by_quantity['quantity'].values)
            ax2.set_xticks(range(len(categories_by_quantity)))
            ax2.set_xticklabels(categories_by_quantity['category'].values, rotation=45, ha='right')
            ax2.set_title('Количество продаж по категориям')
            ax2.set_ylabel('Количество проданных единиц')
            ax2.grid(True, alpha=0.3, axis='y')

            # 3. Количество заказов по категориям
            ax3 = axes[1, 0]
            categories_by_orders = categories_df.sort_values('orders_count', ascending=False)
            ax3.bar(range(len(categories_by_orders)), categories_by_orders['orders_count'].values)
            ax3.set_xticks(range(len(categories_by_orders)))
            ax3.set_xticklabels(categories_by_orders['category'].values, rotation=45, ha='right')
            ax3.set_title('Количество заказов по категориям')
            ax3.set_ylabel('Количество заказов')
            ax3.grid(True, alpha=0.3, axis='y')

            # 4. Распределение выручки по категориям (круговая диаграмма)
            ax4 = axes[1, 1]

            # Объединение мелких категорий в "Другие"
            revenue_threshold = categories_df['revenue'].sum() * 0.05  # 5% от общей выручки
            main_categories = categories_df[categories_df['revenue'] >= revenue_threshold]
            other_revenue = categories_df[categories_df['revenue'] < revenue_threshold]['revenue'].sum()

            if other_revenue > 0:
                main_categories = pd.concat([
                    main_categories,
                    pd.DataFrame([{'category': 'Другие', 'revenue': other_revenue}])
                ])

            ax4.pie(main_categories['revenue'], labels=main_categories['category'],
                    autopct='%1.1f%%', startangle=90)
            ax4.set_title('Распределение выручки по категориям')

            plt.tight_layout()
            return fig

        except Exception as e:
            print(f"Ошибка построения графика распределения по категориям: {e}")
            return self.create_empty_plot(f"Ошибка: {str(e)}")

    def plot_client_network(self, start_date: str, end_date: str) -> plt.Figure:
        """
        Построить граф связей клиентов.

        Parameters
        ----------
        start_date : str
            Начальная дата.
        end_date : str
            Конечная дата.

        Returns
        -------
        plt.Figure
            Объект графика.
        """
        try:
            # Получение всех заказов за период
            orders = self.db.get_all_orders()
            filtered_orders = []
            for order in orders:
                if start_date <= order.order_date <= end_date:
                    filtered_orders.append(order)

            if not filtered_orders:
                return self.create_empty_plot("Нет данных о заказах")

            # Создание графа
            G = nx.Graph()

            # Добавление клиентов как узлов
            clients = self.db.get_all_clients()
            client_cities = {}

            for client in clients:
                G.add_node(client.id, label=client.full_name, city=client.city)
                if client.city:
                    client_cities[client.id] = client.city

            # Построение связей на основе общего города
            city_groups = {}
            for client_id, city in client_cities.items():
                if city not in city_groups:
                    city_groups[city] = []
                city_groups[city].append(client_id)

            # Добавление ребер между клиентами из одного города
            for city, client_ids in city_groups.items():
                if len(client_ids) > 1:
                    for i in range(len(client_ids)):
                        for j in range(i + 1, len(client_ids)):
                            G.add_edge(client_ids[i], client_ids[j],
                                       weight=1.0, type='city')

            # Добавление связей на основе общих товаров
            product_clients = {}

            for order in filtered_orders:
                client_id = order.client_id
                for item in order.items:
                    product_id = item.product_id
                    if product_id not in product_clients:
                        product_clients[product_id] = []
                    product_clients[product_id].append(client_id)

            # Добавление ребер между клиентами, купившими одинаковые товары
            for product_id, client_ids in product_clients.items():
                if len(client_ids) > 1:
                    for i in range(len(client_ids)):
                        for j in range(i + 1, len(client_ids)):
                            if G.has_edge(client_ids[i], client_ids[j]):
                                # Увеличиваем вес существующего ребра
                                current_weight = G[client_ids[i]][client_ids[j]]['weight']
                                G[client_ids[i]][client_ids[j]]['weight'] = current_weight + 0.5
                            else:
                                G.add_edge(client_ids[i], client_ids[j],
                                           weight=0.5, type='product')

            # Проверка, есть ли связи в графе
            if G.number_of_edges() == 0:
                return self.create_empty_plot("Нет связей между клиентами")

            # Создание графика
            fig, axes = plt.subplots(1, 2, figsize=(14, 7))
            fig.suptitle('Граф связей клиентов', fontsize=16, fontweight='bold')

            # 1. Основной граф
            ax1 = axes[0]

            # Позиционирование узлов
            pos = nx.spring_layout(G, k=2, iterations=50)

            # Разделение узлов по типам связей для разных цветов
            city_edges = [(u, v) for (u, v, d) in G.edges(data=True) if d['type'] == 'city']
            product_edges = [(u, v) for (u, v, d) in G.edges(data=True) if d['type'] == 'product']

            # Размер узлов зависит от степени (количества связей)
            node_sizes = [G.degree(node) * 100 for node in G.nodes()]

            # Рисование графа
            nx.draw_networkx_nodes(G, pos, node_size=node_sizes,
                                   node_color='lightblue', alpha=0.8, ax=ax1)

            # Рисование ребер разных типов разными стилями
            nx.draw_networkx_edges(G, pos, edgelist=city_edges,
                                   width=2, alpha=0.5, edge_color='red',
                                   style='dashed', ax=ax1)
            nx.draw_networkx_edges(G, pos, edgelist=product_edges,
                                   width=[G[u][v]['weight'] * 2 for u, v in product_edges],
                                   alpha=0.3, edge_color='blue', ax=ax1)

            # Подписи узлов (только для узлов с небольшой степенью для читаемости)
            labels = {}
            for node in G.nodes():
                if G.degree(node) < 5:  # Показываем только узлы с небольшим количеством связей
                    labels[node] = G.nodes[node]['label'][:10] + "..." if len(G.nodes[node]['label']) > 10 else \
                    G.nodes[node]['label']

            nx.draw_networkx_labels(G, pos, labels, font_size=8, ax=ax1)

            ax1.set_title('Структура связей клиентов')
            ax1.axis('off')

            # Добавление легенды
            from matplotlib.patches import Patch
            legend_elements = [
                Patch(facecolor='lightblue', alpha=0.8, label='Клиент'),
                Patch(facecolor='white', edgecolor='red', linestyle='dashed',
                      linewidth=2, label='Связь по городу'),
                Patch(facecolor='white', edgecolor='blue', alpha=0.3,
                      linewidth=2, label='Связь по товарам')
            ]
            ax1.legend(handles=legend_elements, loc='upper right')

            # 2. Статистика графа
            ax2 = axes[1]
            ax2.axis('off')

            # Расчет статистики
            stats_text = f"""
            Статистика графа:

            Всего клиентов: {G.number_of_nodes()}
            Всего связей: {G.number_of_edges()}

            Связи по городам: {len(city_edges)}
            Связи по товарам: {len(product_edges)}

            Средняя степень: {np.mean([d for n, d in G.degree()]):.2f}
            Плотность графа: {nx.density(G):.4f}

            Компоненты связности: {nx.number_connected_components(G)}

            Топ клиентов по связям:
            """

            # Топ клиентов по степени (количеству связей)
            top_clients_by_degree = sorted(G.degree(), key=lambda x: x[1], reverse=True)[:5]

            for i, (client_id, degree) in enumerate(top_clients_by_degree, 1):
                client = self.db.get_client(client_id)
                if client:
                    stats_text += f"\n{i}. {client.full_name[:20]}... ({degree} связей)"

            ax2.text(0.05, 0.95, stats_text, transform=ax2.transAxes,
                     fontsize=10, verticalalignment='top',
                     bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

            plt.tight_layout()
            return fig

        except Exception as e:
            print(f"Ошибка построения графа связей клиентов: {e}")
            return self.create_empty_plot(f"Ошибка: {str(e)}")

    def create_empty_plot(self, message: str) -> plt.Figure:
        """
        Создать пустой график с сообщением.

        Parameters
        ----------
        message : str
            Сообщение для отображения.

        Returns
        -------
        plt.Figure
            Объект графика с сообщением.
        """
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.text(0.5, 0.5, message,
                horizontalalignment='center',
                verticalalignment='center',
                transform=ax.transAxes,
                fontsize=12,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        ax.axis('off')
        plt.tight_layout()
        return fig

    def generate_report(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """
        Сгенерировать текстовый отчет по анализу данных.

        Parameters
        ----------
        start_date : str
            Начальная дата.
        end_date : str
            Конечная дата.

        Returns
        -------
        Dict[str, Any]
            Словарь с данными отчета.
        """
        try:
            # Получение статистики из БД
            stats = self.db.get_sales_statistics(start_date, end_date)

            # Получение данных для отчета
            orders_df = self.get_orders_dataframe(start_date, end_date)
            clients_df = self.get_clients_dataframe()

            report = {
                'period': f"{start_date} - {end_date}",
                'summary': {
                    'total_orders': stats.get('order_count', 0),
                    'total_revenue': stats.get('total_revenue', 0),
                    'avg_order_value': stats.get('avg_order_value', 0),
                    'unique_clients': 0,
                    'unique_products': 0
                },
                'top_clients': [],
                'top_products': [],
                'insights': []
            }

            # Расчет уникальных клиентов и товаров
            if not orders_df.empty:
                report['summary']['unique_clients'] = orders_df['client_id'].nunique()

            if 'top_products' in stats:
                report['summary']['unique_products'] = len(stats['top_products'])

            # Топ клиенты
            if 'top_clients' in stats:
                report['top_clients'] = stats['top_clients'][:5]

            # Топ товары
            if 'top_products' in stats:
                report['top_products'] = stats['top_products'][:5]

            # Генерация инсайтов
            insights = []

            # Инсайт по динамике продаж
            if not orders_df.empty and len(orders_df) > 1:
                daily_revenue = orders_df.groupby('order_date')['total_amount'].sum()
                if len(daily_revenue) > 1:
                    growth = (daily_revenue.iloc[-1] - daily_revenue.iloc[0]) / daily_revenue.iloc[0] * 100
                    if growth > 0:
                        insights.append(f"Рост продаж за период: +{growth:.1f}%")
                    else:
                        insights.append(f"Спад продаж за период: {growth:.1f}%")

            # Инсайт по среднему чеку
            if report['summary']['avg_order_value'] > 0:
                insights.append(f"Средний чек: {report['summary']['avg_order_value']:.2f} руб.")

            # Инсайт по топ клиенту
            if report['top_clients']:
                top_client = report['top_clients'][0]
                insights.append(f"Топ клиент: {top_client['full_name']} ({top_client['total_spent']:.2f} руб.)")

            # Инсайт по топ товару
            if report['top_products']:
                top_product = report['top_products'][0]
                insights.append(f"Топ товар: {top_product['name']} ({top_product['total_revenue']:.2f} руб.)")

            report['insights'] = insights

            return report

        except Exception as e:
            print(f"Ошибка генерации отчета: {e}")
            return {'error': str(e)}

    def custom_sort_orders(self, orders: List[Order], sort_key: str = 'date',
                           reverse: bool = False) -> List[Order]:
        """
        Пользовательская сортировка заказов.
        Демонстрация использования лямбда-функций для сортировки.

        Parameters
        ----------
        orders : List[Order]
            Список заказов для сортировки.
        sort_key : str
            Ключ сортировки ('date', 'total', 'client', 'status').
        reverse : bool
            Обратный порядок сортировки.

        Returns
        -------
        List[Order]
            Отсортированный список заказов.
        """
        # Использование лямбда-функций для сортировки
        if sort_key == 'date':
            sorted_orders = sorted(orders,
                                   key=lambda x: x.order_date,
                                   reverse=reverse)
        elif sort_key == 'total':
            sorted_orders = sorted(orders,
                                   key=lambda x: x.total_amount,
                                   reverse=reverse)
        elif sort_key == 'client':
            # Для сортировки по клиенту нужен доступ к данным клиента
            # Используем демонстрационную реализацию
            def get_client_name(order):
                client = self.db.get_client(order.client_id)
                return client.full_name if client else ""

            sorted_orders = sorted(orders,
                                   key=lambda x: get_client_name(x),
                                   reverse=reverse)
        elif sort_key == 'status':
            sorted_orders = sorted(orders,
                                   key=lambda x: x.status,
                                   reverse=reverse)
        else:
            sorted_orders = orders

        return sorted_orders

    def recursive_factorial(self, n: int) -> int:
        """
        Вычисление факториала с помощью рекурсии.
        Демонстрация рекурсивной функции.

        Parameters
        ----------
        n : int
            Число для вычисления факториала.

        Returns
        -------
        int
            Факториал числа n.

        Raises
        ------
        ValueError
            Если n отрицательное.
        """
        if n < 0:
            raise ValueError("Факториал определен только для неотрицательных чисел")

        # Базовый случай рекурсии
        if n == 0 or n == 1:
            return 1

        # Рекурсивный случай
        return n * self.recursive_factorial(n - 1)