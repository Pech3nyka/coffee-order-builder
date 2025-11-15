from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, List


@dataclass(frozen=True)
class CoffeeOrder:
    base: str
    size: str
    milk: str
    syrups: Tuple[str, ...]
    sugar: int
    iced: bool
    price: float
    description: str

    def __str__(self) -> str:
        return self.description or f"{self.size} {self.base} ({self.price:.2f})"


class CoffeeOrderBuilder:
    """
    Coffee order builder.

    Правила:
    - база: обязательно, одно из эспрессо / американо / латте / капучино
    - размер: обязательно, маленький / средний / большой
    - молоко: нет / цельное / обезжиренное / овсяное / соевое
    - сиропы: максимум 4, дубликаты игнорируются
    - сахар: 0..5
    - лед: добавляет фиксированную доплату
    """

    BASE_PRICES = {
        "эспрессо": 200.0,
        "американо": 250.0,
        "латте": 300.0,
        "капучино": 320.0,
    }

    SIZE_MULTIPLIER = {
        "маленький": 1.0,
        "средний": 1.2,
        "большой": 1.4,
    }

    MILK_PRICES = {
        "нет": 0.0,
        "цельное": 30.0,
        "обезжиренное": 30.0,
        "овсяное": 60.0,
        "соевое": 50.0,
    }

    SYRUP_PRICE = 40.0
    MAX_SYRUPS = 4
    ICE_SURCHARGE = 0.2
    MAX_SUGAR = 5

    VALID_BASES = tuple(BASE_PRICES.keys())
    VALID_SIZES = tuple(SIZE_MULTIPLIER.keys())
    VALID_MILKS = tuple(MILK_PRICES.keys())

    def __init__(self) -> None:
        self.base: str | None = None
        self.size: str | None = None
        self.milk: str = "нет"
        self._syrups: List[str] = []
        self.sugar: int = 0
        self.iced: bool = False

    def set_base(self, base: str) -> "CoffeeOrderBuilder":
        if base not in self.VALID_BASES:
            raise ValueError(f"Неверный тип кофе: {base}")
        self.base = base
        return self

    def set_size(self, size: str) -> "CoffeeOrderBuilder":
        if size not in self.VALID_SIZES:
            raise ValueError(f"Неверный размер: {size}")
        self.size = size
        return self

    def set_milk(self, milk: str) -> "CoffeeOrderBuilder":
        if milk not in self.VALID_MILKS:
            raise ValueError(f"Неверный тип молока: {milk}")
        self.milk = milk
        return self

    def add_syrup(self, name: str) -> "CoffeeOrderBuilder":
        if name not in self._syrups:
            if len(self._syrups) >= self.MAX_SYRUPS:
                raise ValueError("Слишком много сиропов (максимум 4).")
            self._syrups.append(name)
        return self

    def set_sugar(self, teaspoons: int) -> "CoffeeOrderBuilder":
        if not (0 <= teaspoons <= self.MAX_SUGAR):
            raise ValueError("Сахар должен быть в диапазоне 0..5")
        self.sugar = teaspoons
        return self

    def set_iced(self, iced: bool = True) -> "CoffeeOrderBuilder":
        self.iced = iced
        return self

    def clear_extras(self) -> "CoffeeOrderBuilder":
        self.milk = "нет"
        self._syrups = []
        self.sugar = 0
        self.iced = False
        return self

    def build(self) -> CoffeeOrder:
        if not self.base:
            raise ValueError("Не указана база кофе.")
        if not self.size:
            raise ValueError("Не указан размер кофе.")

        syrups_tuple = tuple(self._syrups)

        price = self.BASE_PRICES[self.base]
        price *= self.SIZE_MULTIPLIER[self.size]
        price += self.MILK_PRICES[self.milk]
        price += len(syrups_tuple) * self.SYRUP_PRICE
        if self.iced:
            price += self.ICE_SURCHARGE

        parts = [f"{self.size} {self.base}"]

        if self.milk != "нет":
            parts.append(f"с {self.milk} молоком")

        if syrups_tuple:
            parts.append("+" + ", ".join(syrups_tuple) + " сироп")

        if self.iced:
            parts.append("(со льдом)")

        if self.sugar > 0:
            parts.append(f"{self.sugar} ч.л. сахара")

        description = " ".join(parts)

        return CoffeeOrder(
            base=self.base,
            size=self.size,
            milk=self.milk,
            syrups=syrups_tuple,
            sugar=self.sugar,
            iced=self.iced,
            price=price,
            description=description,
        )


#ТЕСТЫ
if __name__ == "__main__":
    b = CoffeeOrderBuilder()

    order1 = (
        b.set_base("эспрессо")
        .set_size("средний")
        .set_milk("овсяное")
        .add_syrup("ваниль")
        .add_syrup("карамель")
        .set_sugar(2)
        .set_iced()
        .build()
    )

    assert isinstance(order1, CoffeeOrder)
    assert order1.price > 0
    assert "овсяное" in order1.description
    assert "ваниль" in order1.description
    assert order1.iced is True

    order2 = (
        b.set_milk("нет")
        .set_sugar(0)
        .set_iced(False)
        .add_syrup("лесной орех")
        .build()
    )

    assert order1 != order2
    assert "овсяное" not in order2.description
    assert order2.price > 0

    try:
        CoffeeOrderBuilder().set_size("маленький").build()
    except ValueError:
        pass
    else:
        raise AssertionError("Отсутствующая база должна вызвать ValueError")

    try:
        CoffeeOrderBuilder().set_base("латте").build()
    except ValueError:
        pass
    else:
        raise AssertionError("Отсутствующий размер должен вызвать ValueError")

    try:
        CoffeeOrderBuilder().set_base("латте").set_size("маленький").set_sugar(7).build()
    except ValueError:
        pass
    else:
        raise AssertionError("Не сработало ограничение сахара")

    b2 = CoffeeOrderBuilder().set_base("эспрессо").set_size("маленький")
    b2.add_syrup("ваниль").add_syrup("ваниль")
    o = b2.build()
    assert len(o.syrups) == 1

    iced_price = (
        CoffeeOrderBuilder()
        .set_base("эспрессо")
        .set_size("маленький")
        .set_iced(True)
        .build()
        .price
    )
    not_iced_price = (
        CoffeeOrderBuilder()
        .set_base("эспрессо")
        .set_size("маленький")
        .set_iced(False)
        .build()
        .price
    )
    assert iced_price > not_iced_price

    print("Все тесты пройдены!")
