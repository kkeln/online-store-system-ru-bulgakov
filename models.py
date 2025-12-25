"""
Модуль содержит классы данных для системы учёта заказов.
Реализует ООП подход с использованием инкапсуляции, наследования и полиморфизма.
"""

import re
from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from abc import ABC, abstractmethod


class Validator:
    """Класс для валидации данных с использованием регулярных выражений."""

    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Проверяет корректность email адреса.

        Parameters
        ----------
        email : str
            Email адрес для проверки.

        Returns
        -------
        bool
            True если email корректен, иначе False.
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Проверяет корректность номера телефона.

        Parameters
        ----------
        phone : str
            Номер телефона для проверки.

        Returns
        -------
        bool
            True если номер корректен, иначе False.
        """
        # Паттерн для российских номеров телефона
        pattern = r'^(\+7|8)[\s\-]?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}$'
        return bool(re.match(pattern, phone))

    @staticmethod
    def validate_date(date_str: str) -> bool:
        """
        Проверяет корректность даты в формате YYYY-MM-DD.

        Parameters
        ----------
        date_str : str
            Дата для проверки.

        Returns
        -------
        bool
            True если дата корректна, иначе False.
        """
        pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(pattern, date_str):
            return False

        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False


class BaseEntity(ABC):
    """Абстрактный базовый класс для всех сущностей."""

    def __init__(self, id: Optional[int] = None):
        """
        Инициализация базовой сущности.

        Parameters
        ----------
        id : Optional[int], optional
            Идентификатор сущности, по умолчанию None.
        """
        self._id = id

    @property
    def id(self) -> Optional[int]:
        """
        Получить идентификатор сущности.

        Returns
        -------
        Optional[int]
            Идентификатор сущности.
        """
        return self._id

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразовать сущность в словарь.

        Returns
        -------
        Dict[str, Any]
            Словарь с данными сущности.
        """
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaseEntity':
        """
        Создать сущность из словаря.

        Parameters
        ----------
        data : Dict[str, Any]
            Словарь с данными.

        Returns
        -------
        BaseEntity
            Созданная сущность.
        """
        pass


class Product(BaseEntity):
    """Класс товара."""

    def __init__(self, name: str, price: float, category: str,
                 description: str = "", id: Optional[int] = None):
        """
        Инициализация товара.

        Parameters
        ----------
        name : str
            Название товара.
        price : float
            Цена товара.
        category : str
            Категория товара.
        description : str, optional
            Описание товара, по умолчанию "".
        id : Optional[int], optional
            Идентификатор товара, по умолчанию None.
        """
        super().__init__(id)
        self._name = name
        self._price = price
        self._category = category
        self._description = description

    @property
    def name(self) -> str:
        """
        Получить название товара.

        Returns
        -------
        str
            Название товара.
        """
        return self._name

    @property
    def price(self) -> float:
        """
        Получить цену товара.

        Returns
        -------
        float
            Цена товара.
        """
        return self._price

    @property
    def category(self) -> str:
        """
        Получить категорию товара.

        Returns
        -------
        str
            Категория товара.
        """
        return self._category

    @property
    def description(self) -> str:
        """
        Получить описание товара.

        Returns
        -------
        str
            Описание товара.
        """
        return self._description

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразовать товар в словарь.

        Returns
        -------
        Dict[str, Any]
            Словарь с данными товара.
        """
        return {
            'id': self._id,
            'name': self._name,
            'price': self._price,
            'category': self._category,
            'description': self._description
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Product':
        """
        Создать товар из словаря.

        Parameters
        ----------
        data : Dict[str, Any]
            Словарь с данными товара.

        Returns
        -------
        Product
            Созданный товар.
        """
        return cls(
            id=data.get('id'),
            name=data['name'],
            price=data['price'],
            category=data['category'],
            description=data.get('description', '')
        )

    def __str__(self) -> str:
        """
        Строковое представление товара.

        Returns
        -------
        str
            Строковое представление.
        """
        return f"Product(id={self._id}, name={self._name}, price={self._price})"


class Client(BaseEntity):
    """Класс клиента."""

    def __init__(self, full_name: str, email: str, phone: str,
                 address: str = "", city: str = "",
                 registration_date: Optional[str] = None,
                 id: Optional[int] = None):
        """
        Инициализация клиента.

        Parameters
        ----------
        full_name : str
            Полное имя клиента.
        email : str
            Email клиента.
        phone : str
            Телефон клиента.
        address : str, optional
            Адрес клиента, по умолчанию "".
        city : str, optional
            Город клиента, по умолчанию "".
        registration_date : Optional[str], optional
            Дата регистрации, по умолчанию None.
        id : Optional[int], optional
            Идентификатор клиента, по умолчанию None.

        Raises
        ------
        ValueError
            Если email или телефон не прошли валидацию.
        """
        super().__init__(id)

        if not Validator.validate_email(email):
            raise ValueError(f"Некорректный email: {email}")

        if not Validator.validate_phone(phone):
            raise ValueError(f"Некорректный номер телефона: {phone}")

        self._full_name = full_name
        self._email = email
        self._phone = phone
        self._address = address
        self._city = city
        self._registration_date = registration_date or datetime.now().strftime('%Y-%m-%d')

    @property
    def full_name(self) -> str:
        """
        Получить полное имя клиента.

        Returns
        -------
        str
            Полное имя клиента.
        """
        return self._full_name

    @property
    def email(self) -> str:
        """
        Получить email клиента.

        Returns
        -------
        str
            Email клиента.
        """
        return self._email

    @property
    def phone(self) -> str:
        """
        Получить телефон клиента.

        Returns
        -------
        str
            Телефон клиента.
        """
        return self._phone

    @property
    def address(self) -> str:
        """
        Получить адрес клиента.

        Returns
        -------
        str
            Адрес клиента.
        """
        return self._address

    @property
    def city(self) -> str:
        """
        Получить город клиента.

        Returns
        -------
        str
            Город клиента.
        """
        return self._city

    @property
    def registration_date(self) -> str:
        """
        Получить дату регистрации.

        Returns
        -------
        str
            Дата регистрации.
        """
        return self._registration_date

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразовать клиента в словарь.

        Returns
        -------
        Dict[str, Any]
            Словарь с данными клиента.
        """
        return {
            'id': self._id,
            'full_name': self._full_name,
            'email': self._email,
            'phone': self._phone,
            'address': self._address,
            'city': self._city,
            'registration_date': self._registration_date
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Client':
        """
        Создать клиента из словаря.

        Parameters
        ----------
        data : Dict[str, Any]
            Словарь с данными клиента.

        Returns
        -------
        Client
            Созданный клиент.
        """
        return cls(
            id=data.get('id'),
            full_name=data['full_name'],
            email=data['email'],
            phone=data['phone'],
            address=data.get('address', ''),
            city=data.get('city', ''),
            registration_date=data.get('registration_date')
        )

    def __str__(self) -> str:
        """
        Строковое представление клиента.

        Returns
        -------
        str
            Строковое представление.
        """
        return f"Client(id={self._id}, name={self._full_name}, email={self._email})"


class OrderItem:
    """Класс элемента заказа."""

    def __init__(self, product_id: int, quantity: int, unit_price: float):
        """
        Инициализация элемента заказа.

        Parameters
        ----------
        product_id : int
            Идентификатор товара.
        quantity : int
            Количество товара.
        unit_price : float
            Цена за единицу товара.
        """
        self._product_id = product_id
        self._quantity = quantity
        self._unit_price = unit_price

    @property
    def product_id(self) -> int:
        """
        Получить идентификатор товара.

        Returns
        -------
        int
            Идентификатор товара.
        """
        return self._product_id

    @property
    def quantity(self) -> int:
        """
        Получить количество товара.

        Returns
        -------
        int
            Количество товара.
        """
        return self._quantity

    @property
    def unit_price(self) -> float:
        """
        Получить цену за единицу товара.

        Returns
        -------
        float
            Цена за единицу.
        """
        return self._unit_price

    @property
    def total_price(self) -> float:
        """
        Получить общую стоимость элемента заказа.

        Returns
        -------
        float
            Общая стоимость.
        """
        return self._quantity * self._unit_price

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразовать элемент заказа в словарь.

        Returns
        -------
        Dict[str, Any]
            Словарь с данными элемента заказа.
        """
        return {
            'product_id': self._product_id,
            'quantity': self._quantity,
            'unit_price': self._unit_price,
            'total_price': self.total_price
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'OrderItem':
        """
        Создать элемент заказа из словаря.

        Parameters
        ----------
        data : Dict[str, Any]
            Словарь с данными элемента заказа.

        Returns
        -------
        OrderItem
            Созданный элемент заказа.
        """
        return cls(
            product_id=data['product_id'],
            quantity=data['quantity'],
            unit_price=data['unit_price']
        )


class Order(BaseEntity):
    """Класс заказа."""

    def __init__(self, client_id: int, order_date: str,
                 status: str = "pending", items: List[OrderItem] = None,
                 id: Optional[int] = None):
        """
        Инициализация заказа.

        Parameters
        ----------
        client_id : int
            Идентификатор клиента.
        order_date : str
            Дата заказа.
        status : str, optional
            Статус заказа, по умолчанию "pending".
        items : List[OrderItem], optional
            Список элементов заказа, по умолчанию None.
        id : Optional[int], optional
            Идентификатор заказа, по умолчанию None.

        Raises
        ------
        ValueError
            Если дата заказа некорректна.
        """
        super().__init__(id)

        if not Validator.validate_date(order_date):
            raise ValueError(f"Некорректная дата заказа: {order_date}")

        self._client_id = client_id
        self._order_date = order_date
        self._status = status
        self._items = items or []

    @property
    def client_id(self) -> int:
        """
        Получить идентификатор клиента.

        Returns
        -------
        int
            Идентификатор клиента.
        """
        return self._client_id

    @property
    def order_date(self) -> str:
        """
        Получить дату заказа.

        Returns
        -------
        str
            Дата заказа.
        """
        return self._order_date

    @property
    def status(self) -> str:
        """
        Получить статус заказа.

        Returns
        -------
        str
            Статус заказа.
        """
        return self._status

    @status.setter
    def status(self, value: str):
        """
        Установить статус заказа.

        Parameters
        ----------
        value : str
            Новый статус заказа.
        """
        self._status = value

    @property
    def items(self) -> List[OrderItem]:
        """
        Получить список элементов заказа.

        Returns
        -------
        List[OrderItem]
            Список элементов заказа.
        """
        return self._items

    def add_item(self, item: OrderItem):
        """
        Добавить элемент в заказ.

        Parameters
        ----------
        item : OrderItem
            Элемент заказа для добавления.
        """
        self._items.append(item)

    def remove_item(self, product_id: int) -> bool:
        """
        Удалить элемент из заказа по идентификатору товара.

        Parameters
        ----------
        product_id : int
            Идентификатор товара.

        Returns
        -------
        bool
            True если элемент был удален, иначе False.
        """
        for i, item in enumerate(self._items):
            if item.product_id == product_id:
                self._items.pop(i)
                return True
        return False

    @property
    def total_amount(self) -> float:
        """
        Получить общую сумму заказа.

        Returns
        -------
        float
            Общая сумма заказа.
        """
        return sum(item.total_price for item in self._items)

    @property
    def item_count(self) -> int:
        """
        Получить общее количество товаров в заказе.

        Returns
        -------
        int
            Общее количество товаров.
        """
        return sum(item.quantity for item in self._items)

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразовать заказ в словарь.

        Returns
        -------
        Dict[str, Any]
            Словарь с данными заказа.
        """
        return {
            'id': self._id,
            'client_id': self._client_id,
            'order_date': self._order_date,
            'status': self._status,
            'total_amount': self.total_amount,
            'item_count': self.item_count,
            'items': [item.to_dict() for item in self._items]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Order':
        """
        Создать заказ из словаря.

        Parameters
        ----------
        data : Dict[str, Any]
            Словарь с данными заказа.

        Returns
        -------
        Order
            Созданный заказ.
        """
        order = cls(
            id=data.get('id'),
            client_id=data['client_id'],
            order_date=data['order_date'],
            status=data.get('status', 'pending')
        )

        if 'items' in data:
            for item_data in data['items']:
                order.add_item(OrderItem.from_dict(item_data))

        return order

    def __str__(self) -> str:
        """
        Строковое представление заказа.

        Returns
        -------
        str
            Строковое представление.
        """
        return f"Order(id={self._id}, client_id={self._client_id}, date={self._order_date}, total={self.total_amount})"


# Классы для демонстрации полиморфизма
class EntityProcessor(ABC):
    """Абстрактный класс для обработки сущностей."""

    @abstractmethod
    def process(self, entity: BaseEntity) -> str:
        """
        Обработать сущность.

        Parameters
        ----------
        entity : BaseEntity
            Сущность для обработки.

        Returns
        -------
        str
            Результат обработки.
        """
        pass


class ClientProcessor(EntityProcessor):
    """Обработчик клиентов."""

    def process(self, entity: BaseEntity) -> str:
        """
        Обработать клиента.

        Parameters
        ----------
        entity : BaseEntity
            Клиент для обработки.

        Returns
        -------
        str
            Информация о клиенте.
        """
        if isinstance(entity, Client):
            return f"Обработка клиента: {entity.full_name}, Email: {entity.email}"
        return "Неверный тип сущности для обработчика клиентов"


class OrderProcessor(EntityProcessor):
    """Обработчик заказов."""

    def process(self, entity: BaseEntity) -> str:
        """
        Обработать заказ.

        Parameters
        ----------
        entity : BaseEntity
            Заказ для обработки.

        Returns
        -------
        str
            Информация о заказе.
        """
        if isinstance(entity, Order):
            return f"Обработка заказа: #{entity.id}, Сумма: {entity.total_amount}, Статус: {entity.status}"
        return "Неверный тип сущности для обработчика заказов"


def process_entities(entities: List[BaseEntity], processor: EntityProcessor) -> List[str]:
    """
    Обработать список сущностей с помощью указанного процессора.
    Демонстрация полиморфизма.

    Parameters
    ----------
    entities : List[BaseEntity]
        Список сущностей для обработки.
    processor : EntityProcessor
        Процессор для обработки сущностей.

    Returns
    -------
    List[str]
        Список результатов обработки.
    """
    return [processor.process(entity) for entity in entities]