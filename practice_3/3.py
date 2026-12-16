"""Практика 3: модель онлайн-магазина."""

from decimal import Decimal, ROUND_HALF_UP


class Product:
    """Товар с ценой, остатком и категорией."""

    def __init__(
        self, name: str, price: float, stock: int, category: str
    ) -> None:
        """Сохранить данные товара, проверив цену и остаток."""
        self.price = Decimal(str(price))
        if not self.price.is_finite() or self.price < 0 or stock < 0:
            raise ValueError("Некорректная цена или остаток.")
        self.name = name
        self.stock = stock
        self.category = category

    def __str__(self) -> str:
        """Вернуть название товара."""
        return self.name


class Customer:
    """Покупатель и его история заказов."""

    def __init__(self, name: str, customer_id: int) -> None:
        """Сохранить имя и идентификатор покупателя."""
        self.name = name
        self.customer_id = customer_id
        self.orders = []

    def show_orders(self) -> None:
        """Напечатать историю оформленных заказов."""
        for order in self.orders:
            print(order)


class ShoppingCart:
    """Корзина конкретного покупателя."""

    def __init__(self, customer: Customer) -> None:
        """Создать пустую корзину покупателя."""
        self.customer = customer
        self.items: dict[Product, int] = {}

    def add_product(self, product: Product, quantity: int) -> None:
        """Добавить товар, не превышая доступный остаток."""
        current = self.items.get(product, 0)
        if quantity <= 0 or current + quantity > product.stock:
            raise ValueError(f"Некорректное количество товара: {product}")
        self.items[product] = current + quantity

    def remove_product(self, product: Product) -> None:
        """Удалить товар из корзины."""
        self.items.pop(product, None)

    def update_quantity(self, product: Product, quantity: int) -> None:
        """Изменить количество; ноль удаляет позицию."""
        if product not in self.items:
            raise ValueError("Товара нет в корзине.")
        if not 0 <= quantity <= product.stock:
            raise ValueError("Количество выходит за пределы остатка.")
        if quantity == 0:
            self.remove_product(product)
        else:
            self.items[product] = quantity

    def show_cart(self) -> None:
        """Напечатать товары, их количество и стоимость."""
        for product, quantity in self.items.items():
            cost = product.price * quantity
            print(f"{product}: {quantity} шт. — {cost} руб.")


class Order:
    """Заказ с расчётом скидки, налога и списанием остатка."""

    def __init__(
        self, customer: Customer, cart: ShoppingCart,
        discount: float = 0, tax: float = 0.12
    ) -> None:
        """Создать заказ; скидка и налог передаются долями единицы."""
        if customer is not cart.customer:
            raise ValueError("Это не ваша корзина.")
        if not 0 <= discount <= 1 or tax < 0:
            raise ValueError("Некорректная скидка или налог.")
        self.customer = customer
        self.cart = cart
        self.items = cart.items.copy()
        self.prices = {product: product.price for product in self.items}
        self.discount = Decimal(str(discount))
        self.tax = Decimal(str(tax))
        self.total_price = Decimal("0.00")
        self.placed = False

    def calculate_total_price(self) -> Decimal:
        """Вычислить итоговую цену после скидки и начисления налога."""
        total = sum(
            self.prices[product] * quantity
            for product, quantity in self.items.items()
        )
        result = total * (1 - self.discount) * (1 + self.tax)
        return result.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def order_placing(self) -> None:
        """Проверить остатки, списать товар и сохранить заказ один раз."""
        if self.placed:
            raise ValueError("Заказ уже оформлен.")
        if not self.items:
            raise ValueError("Корзина пуста.")
        for product, quantity in self.items.items():
            if quantity > product.stock:
                raise ValueError(f"Недостаточно товара: {product}")
        self.total_price = self.calculate_total_price()
        for product, quantity in self.items.items():
            product.stock -= quantity
            remaining = self.cart.items.get(product, 0) - quantity
            if remaining > 0:
                self.cart.items[product] = remaining
            else:
                self.cart.remove_product(product)
        self.placed = True
        self.customer.orders.append(self)

    def __str__(self) -> str:
        """Вернуть читаемое представление оформленного заказа."""
        return f"Заказ на сумму {self.total_price:.2f} руб."


def main() -> None:
    """Продемонстрировать операции корзины и покупку."""
    customer = Customer("Иван", 1)
    phone = Product("Телефон", 30000, 10, "Электроника")
    mouse = Product("Мышь", 1500, 20, "Аксессуары")
    case = Product("Чехол", 500, 5, "Аксессуары")
    cart = ShoppingCart(customer)
    cart.add_product(phone, 1)
    cart.add_product(mouse, 2)
    cart.add_product(case, 1)
    cart.remove_product(case)
    cart.update_quantity(mouse, 3)
    cart.show_cart()
    order = Order(customer, cart, discount=0.1, tax=0.2)
    order.order_placing()
    customer.show_orders()


if __name__ == "__main__":
    main()
