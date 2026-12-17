"""Лабораторна 3. Міні-магазин у консолі.

Принципи ООП:
  * Абстракція      - абстрактний клас User з методом run()
  * Інкапсуляція    - приватні поля (_price, _stock, _items), доступ через property/методи
  * Наслідування    - Customer і Admin успадковують User
  * Поліморфізм     - run() у Customer та Admin працює по-різному
Лямбда-функції: форматування ціни, підрахунок суми, сортування, пошук.
"""
from abc import ABC, abstractmethod

# ---------- Лямбда-функції ----------
format_price = lambda value: f"{value:07.2f}грн"          # ххх.ххгрн (напр. 025.50грн)
line_total = lambda product, qty: product.price * qty      # сума по позиції
cart_total = lambda lines: sum(map(lambda l: l[0].price * l[1], lines))
sort_by_name = lambda products: sorted(products, key=lambda p: p.name.lower())
find_by_id = lambda products, pid: next(filter(lambda p: p.id == pid, products), None)
read_int = lambda prompt: int(input(prompt).strip())


class Product:
    """Товар. Ціна й залишок приховані (інкапсуляція)."""

    def __init__(self, pid, name, price, stock):
        self.id = pid
        self.name = name
        self._price = price
        self._stock = stock

    @property
    def price(self):
        return self._price

    @property
    def stock(self):
        return self._stock

    def reduce_stock(self, qty):
        if qty > self._stock:
            raise ValueError("Недостатньо товару на складі")
        self._stock -= qty

    def __str__(self):
        return f"{self.id:>3} | {self.name:<22} | {format_price(self._price)} | в наявності: {self._stock}"


class Cart:
    """Кошик: зберігає {id товару: кількість}."""

    def __init__(self):
        self._items = {}

    def add(self, product, qty):
        in_cart = self._items.get(product.id, 0)
        if qty <= 0:
            raise ValueError("Кількість має бути більшою за 0")
        if in_cart + qty > product.stock:
            raise ValueError(f"Доступно лише {product.stock} шт. (у кошику вже {in_cart})")
        self._items[product.id] = in_cart + qty

    def remove(self, pid):
        if pid not in self._items:
            raise KeyError("Цього товару немає в кошику")
        del self._items[pid]

    def lines(self, products):
        """Список пар (товар, кількість)."""
        return [(find_by_id(products, pid), qty) for pid, qty in self._items.items()]

    def clear(self):
        self._items.clear()

    def is_empty(self):
        return not self._items


class Store:
    """Магазин: каталог товарів."""

    def __init__(self):
        self.products = [
            Product(1, "Ноутбук Lenovo", 25999.99, 5),
            Product(2, "Миша Logitech", 599.50, 20),
            Product(3, "Клавіатура", 1299.00, 12),
            Product(4, "Монітор 24\"", 5499.90, 7),
            Product(5, "Навушники", 899.00, 15),
        ]

    def show_catalog(self):
        print("\n=== КАТАЛОГ ===")
        for p in sort_by_name(self.products):
            print(p)


class User(ABC):
    """Абстрактний користувач."""

    @abstractmethod
    def run(self, store):
        ...


class Customer(User):
    def __init__(self):
        self._cart = Cart()

    def show_cart(self, store):
        lines = self._cart.lines(store.products)
        print("\n=== КОШИК ===")
        if not lines:
            print("Кошик порожній")
            return
        for p, qty in lines:
            print(f"{p.id:>3} | {p.name:<22} | {qty} x {format_price(p.price)} = {format_price(line_total(p, qty))}")
        print(f"РАЗОМ: {format_price(cart_total(lines))}")

    def checkout(self, store):
        if self._cart.is_empty():
            print("Кошик порожній")
            return
        self.show_cart(store)
        lines = self._cart.lines(store.products)
        total = cart_total(lines)
        for p, qty in lines:
            p.reduce_stock(qty)
        self._cart.clear()
        print(f"Дякуємо за покупку! Сплачено: {format_price(total)}")

    def run(self, store):
        actions = {
            "1": lambda: store.show_catalog(),
            "2": lambda: self._add(store),
            "3": lambda: self._remove(store),
            "4": lambda: self.show_cart(store),
            "5": lambda: self.checkout(store),
        }
        while True:
            print("\n--- Покупець ---\n1.Каталог 2.Додати в кошик 3.Видалити з кошика "
                  "4.Кошик 5.Купити 0.Назад")
            choice = input("Вибір: ").strip()
            if choice == "0":
                return
            try:
                actions.get(choice, lambda: print("Невірний пункт"))()
            except (ValueError, KeyError) as e:
                print(f"Помилка: {e}")

    def _add(self, store):
        product = find_by_id(store.products, read_int("ID товару: "))
        if product is None:
            raise KeyError("Товар не знайдено")
        self._cart.add(product, read_int("Кількість: "))
        print("Додано до кошика")

    def _remove(self, store):
        self._cart.remove(read_int("ID товару для видалення: "))
        print("Видалено з кошика")


class Admin(User):
    _PASSWORD = "admin123"

    @classmethod
    def login(cls, password):
        return password == cls._PASSWORD

    def run(self, store):
        print("\n=== ЗАЛИШКИ НА СКЛАДІ (адмін) ===")
        for p in sort_by_name(store.products):
            print(f"{p.id:>3} | {p.name:<22} | залишок: {p.stock}")
        total = sum(map(lambda p: p.price * p.stock, store.products))
        print(f"Вартість залишків: {format_price(total)}")
        low = list(filter(lambda p: p.stock < 6, store.products))
        if low:
            print("Закінчується:", ", ".join(map(lambda p: p.name, low)))


def main():
    store = Store()
    while True:
        print("\n===== МІНІ-МАГАЗИН =====\n1.Увійти як покупець\n2.Увійти як адміністратор\n0.Вихід")
        choice = input("Вибір: ").strip()
        if choice == "1":
            Customer().run(store)
        elif choice == "2":
            if Admin.login(input("Пароль: ")):
                Admin().run(store)
            else:
                print("Невірний пароль")
        elif choice == "0":
            print("До побачення!")
            break
        else:
            print("Невірний пункт")


if __name__ == "__main__":
    main()
