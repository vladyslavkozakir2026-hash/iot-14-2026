"""Модуль для моделювання акваріумів та управління популяцією риб."""

import math
from abc import ABC, abstractmethod
from functools import wraps


def _validate_positive_number(value, field_name):
    """Перевіряє, що значення є скінченним додатним числом (не bool)."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise TypeError(f"{field_name} має бути числом!")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{field_name} має бути скінченним числом, більшим за 0!")


def check_not_empty(method_to_dec):
    """Декоратор для перевірки наявності риб в акваріумі перед виконанням дії."""

    @wraps(method_to_dec)
    def wrapper(self, *args, **kwargs):
        if not self.fishes:
            print(
                f"Декоратор: в акваріумі {self.title} "
                "ще немає рибок для виконання цієї дії!"
            )
            return None
        return method_to_dec(self, *args, **kwargs)

    return wrapper


class BaseAquarium(ABC):
    """Спільний абстрактний базовий клас для акваріумів."""

    @abstractmethod
    def add_fish(self, fish):
        """Додає рибу до акваріума."""


class Fish:
    """Клас, що описує окрему рибу та її параметри утримання."""

    # pylint: disable=too-many-arguments,too-many-instance-attributes
    def __init__(
        self,
        name,
        age,
        species,
        size,
        preffered_food,
        is_Aggressive,
        needed_space,
    ):
        _validate_positive_number(age, "age риби")
        _validate_positive_number(size, "size")
        _validate_positive_number(needed_space, "needed_space")

        if not isinstance(is_Aggressive, bool):
            raise TypeError("Поле is_Aggressive має бути типу bool!")

        self.name = name
        self.age = age
        self.species = species
        self.size = size
        self.preffered_food = preffered_food
        self.is_Aggressive = is_Aggressive
        self.needed_space = needed_space
        self.aquarium = None

    @property
    def species(self):
        """Повертає вид риби."""
        return self.__species

    @species.setter
    def species(self, new_species):
        """Встановлює вид риби з перевіркою на непорожній рядок."""
        if not isinstance(new_species, str):
            raise TypeError("Вид рибки має бути рядком!")
        if not new_species.strip():
            raise ValueError("Вид рибки має бути непорожнім рядком!")
        self.__species = new_species.strip()

    def __str__(self):
        temper = "Агресивна" if self.is_Aggressive else "Мирна"
        return (
            f"{self.__species} '{self.name}' "
            f"(вік: {self.age} р., розмір: {self.size} см, "
            f"{temper}, треба {self.needed_space} м³)"
        )

    def __repr__(self):
        return f"Fish('{self.name}', '{self.__species}', {self.size} см)"


class Aquarium(BaseAquarium):
    """Клас звичайного акваріума з контролем об'єму та сумісності риб."""

    def __init__(self, totalvol, title):
        _validate_positive_number(totalvol, "Об'єм акваріума")
        self.__totalvol = totalvol
        self._fishes = []
        self.title = title

    @property
    def fishes(self):
        """Повертає кортеж риб в акваріумі."""
        return tuple(self._fishes)

    @property
    def free_space(self):
        """Обчислює вільний об'єм акваріума в кубічних метрах."""
        used = sum(f.needed_space for f in self._fishes)
        return round(self.totalvol - used, 2)

    @property
    def totalvol(self):
        """Повертає загальний об'єм акваріума."""
        return self.__totalvol

    def add_fish(self, fish):
        """Додає рибу в акваріум із перевіркою місця та сумісності характерів."""
        if fish in self._fishes:
            print(
                f"[Відмова -> {self.title}] Рибка '{fish.name}' уже є в цьому акваріумі"
            )
            return False

        if fish.aquarium is not None:
            print(
                f"[Відмова -> {self.title}] Рибка '{fish.name}' уже живе в акваріумі "
                f"'{fish.aquarium.title}'!"
            )
            return False

        if fish.needed_space > self.free_space:
            print(
                f"[Відмова -> {self.title}] Замало місця для '{fish.name}'! "
                f"Треба {fish.needed_space} м³, вільно тільки {self.free_space} м³."
            )
            return False

        if self._fishes and self.fishes[0].is_Aggressive != fish.is_Aggressive:
            curtemp = "агресивну" if fish.is_Aggressive else "мирну"
            print(
                f"[Відмова -> {self.title}] Не можна підселити {curtemp} рибу "
                f"'{fish.name}' до риб протилежних за характером!"
            )
            return False

        self._fishes.append(fish)
        fish.aquarium = self

        print(
            f"[Успіх -> {self.title}] Рибку '{fish.name}' додано! "
            f"Вільно місця: {self.free_space} м³."
        )
        return True

    def get_top_3biggest(self):
        """Повертає список із трьох найбільших за розміром риб."""
        sorted_fishes = sorted(self.fishes, key=lambda f: f.size, reverse=True)
        return sorted_fishes[:3]

    @check_not_empty
    def show_top_3biggest(self):
        """Виводить у консоль топ-3 найбільших риб акваріума."""
        print(f"\n--- Топ-3 найбільших риб в акваріумі {self.title} ---")
        top_fishes = self.get_top_3biggest()
        for i, fish in enumerate(top_fishes, start=1):
            print(f"{i}. {fish}")

    def __str__(self):
        return (
            f"Акваріум {self.title}: загальний об'єм {self.__totalvol} м³, "
            f"вільно {self.free_space} м³, рибок: {len(self.fishes)}"
        )


class QuarantineAquarium(Aquarium):
    """Карантинний акваріум з обмеженням на максимальну кількість риб."""

    def __init__(self, totalvol, title, max_fishes=2):
        super().__init__(totalvol, title)
        if not isinstance(max_fishes, int) or isinstance(max_fishes, bool):
            raise TypeError("max_fishes має бути цілим числом!")
        if max_fishes <= 0:
            raise ValueError("max_fishes має бути більшим за 0!")
        self.__max_fishes = max_fishes

    @property
    def max_fishes(self):
        """Повертає максимальну допустиму кількість риб."""
        return self.__max_fishes

    def add_fish(self, fish):
        """Додає рибу з урахуванням ліміту кількості риб у карантині."""
        if len(self.fishes) >= self.max_fishes:
            print(
                f"[Відмова--> {self.title}. "
                f"В акваріумі може бути не більше {self.max_fishes} риб]"
            )
            return False
        return super().add_fish(fish)


def main():
    """Демонстрація роботи класів акваріумів та риб."""
    nemo = Fish("Немо", 1, "Риба-клоун", 6.5, "Планктон", False, 0.2)
    dory = Fish("Дорі", 2, "Блакитний хірург", 12.0, "Водорості", False, 0.3)
    goldie = Fish("Златка", 1.5, "Золота рибка", 15.5, "Корм", False, 0.3)

    shark = Fish("Брюс", 5, "Рифова акула", 120.0, "Риба", True, 2.5)
    piranha = Fish("Зубастик", 2, "Піранья", 25.0, "М'ясо", True, 0.8)
    oscar = Fish("Тайсон", 3, "Астронотус", 30.0, "Креветки", True, 1.0)
    barracuda = Fish("Стріла", 4, "Баракуда", 85.0, "Риба", True, 1.5)

    print("\n=== ПЕРЕВІРКА ПРИВАТНИХ ПОЛІВ ТА @property ===")
    print("Вид рибки (через @property):", nemo.species)
    nemo.species = "Амфіпріон (Риба-клоун)"
    print("Оновлений вид:", nemo.species)
    print("Розмір (публічне поле):", nemo.size, "см")

    print("\n=== АКВАРІУМ #1 (МИРНИЙ) ===")
    aq1 = Aquarium(1.0, "#1")
    print("Об'єм акваріума (через @property):", aq1.totalvol, "м³")

    aq1.add_fish(nemo)
    aq1.add_fish(dory)
    aq1.add_fish(goldie)
    aq1.add_fish(piranha)

    print("\n" + str(aq1))
    aq1.show_top_3biggest()

    print("\n=== АКВАРІУМ #2 (ХИЖИЙ) ===")
    aq2 = Aquarium(6.0, "#2")
    aq2.add_fish(shark)
    aq2.add_fish(piranha)
    aq2.add_fish(oscar)
    aq2.add_fish(barracuda)
    aq2.add_fish(nemo)

    print("\n" + str(aq2))
    aq2.show_top_3biggest()

    aq = Aquarium(100.0, "Морський риф")
    print("=== ТЕСТ 1: Виклик на порожньому акваріумі ===")
    result = aq.get_top_3biggest()
    print("Результат:", result)

    print("\n=== АКВАРІУМ #3 (карантин) характер риб не залежить ===")
    QuarantineAquarium(10, "Дурка", 5)


if __name__ == "__main__":
    main()
