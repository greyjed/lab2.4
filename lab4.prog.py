import time
import copy  # Додано для правильного копіювання об'єктів
from dataclasses import dataclass
from enum import Enum
from typing import List

class HealthStatus(Enum):
    HEALTHY    = "Здоровий(а)"
    SICK       = "Хворий(а)"
    QUARANTINE = "На карантині"

@dataclass
class ShelterConfig:
    shelter_name: str
    location:     str
    max_capacity: int

class Animal:
    def __init__(self, name: str, age: int, status: HealthStatus):
        self.name = name
        self.age = age
        self._status = status
        self._is_adoptable = True

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str):
        if not value.strip():
            raise ValueError("Ім'я не може бути порожнім!")
        self._name = value

    @property
    def age(self) -> int:
        return self._age

    @age.setter
    def age(self, value: int):
        if not (0 <= value <= 30):
            raise ValueError("Вік має бути від 0 до 30 років!")
        self._age = value

    def get_info(self) -> str:
        adoptable = "Доступно" if self._is_adoptable else "Недоступно"
        return f"Ім'я: {self.name}, Вік: {self.age}, Стан: {self._status.value} ({adoptable})"

    def __str__(self) -> str:
        return self.get_info()

    def __add__(self, years: int) -> "Animal":
        if not isinstance(years, int):
            raise TypeError("Можна додавати лише ціле число років!")
        new_obj = copy.copy(self)
        # Оновлюємо вік, зберігаючи логіку обмеження до 30 років
        new_obj.age = min(self.age + years, 30)
        return new_obj

class Dog(Animal):
    def __init__(self, name: str, age: int, status: HealthStatus, breed: str):
        super().__init__(name, age, status)
        self._breed = breed

    def get_info(self) -> str:
        return f"[СОБАКА] {super().get_info()}, Порода: {self._breed}"

class Cat(Animal):
    def __init__(self, name: str, age: int, status: HealthStatus, is_indoor: bool):
        super().__init__(name, age, status)
        self._is_indoor = is_indoor

    def get_info(self) -> str:
        return f"[КІТ] {super().get_info()}, Тип: {'Домашній' if self._is_indoor else 'Вуличний'}"

class Exotic(Animal):
    def __init__(self, name: str, age: int, status: HealthStatus, origin: str):
        super().__init__(name, age, status)
        self._origin = origin

    def get_info(self) -> str:
        return f"[ЕКЗОТ] {super().get_info()}, Країна: {self._origin}"

class Shelter:
    def __init__(self, config: ShelterConfig):
        self.config = config
        self._animals: List[Animal] = []

    def add_animal(self, animal: Animal):
        if len(self._animals) < self.config.max_capacity:
            self._animals.append(animal)
            print(f"  Успішно додано: {animal.name}")
        else:
            print("  Помилка: Притулок переповнений!")

    def show_all(self):
        print(f"\n--- БАЗА ДАНИХ ПРИТУЛКУ: {self.config.shelter_name} ---")
        for animal in self._animals:
            print(" ", animal.get_info())
        print("-" * 50)

    def __iter__(self):
        """Магічний метод __iter__: повертає тварин відсортованих за віком 
        (від молодшої до старшої) замість порядку додавання."""
        return iter(sorted(self._animals, key=lambda a: a.age))

    def __len__(self) -> int:            
        return len(self._animals)

class QuarantineSession:
    # Виправлено: додано лапки на початку опису класу
    """Контекстний менеджер для карантинної процедури
    __enter__: фіксує час початку, встановлює статус QUARANTINE, блокує усиновлення.
    __exit__:  якщо час перевищено — статус залишається QUARANTINE (Time-Out),
               інакше — повертається HEALTHY і усиновлення дозволяється."""

    def __init__(self, animal: Animal, timeout_seconds: int = 5):
        self._animal          = animal
        self._timeout_seconds = timeout_seconds
        self._start_time      = 0.0

    def __enter__(self) -> "QuarantineSession":
        self._start_time           = time.time()
        self._animal._status       = HealthStatus.QUARANTINE
        self._animal._is_adoptable = False
        print(f"\n  -> [ENTER] Карантин розпочато для {self._animal.name}...")
        return self

    def __exit__(self, exc_type, exc_val, traceback) -> bool:
        elapsed = time.time() - self._start_time
        if elapsed > self._timeout_seconds:
            print(f"  <- [EXIT] Час вийшов ({elapsed:.1f} сек). Статус: {self._animal._status.value}.")
        else:
            self._animal._status       = HealthStatus.HEALTHY
            self._animal._is_adoptable = True
            print(f"  <- [EXIT] Карантин завершено вчасно ({elapsed:.1f} сек). Статус: {self._animal._status.value}.")
        return False 

if __name__ == "__main__":
    cfg        = ShelterConfig("MSFA", "Вінниця", 10)
    my_shelter = Shelter(cfg)

    dog1 = Dog("Рекс",  3, HealthStatus.HEALTHY, "Лабрадор")
    dog2 = Dog("Барон", 7, HealthStatus.HEALTHY, "Вівчарка")
    cat1 = Cat("Мурка", 1, HealthStatus.HEALTHY, True)
    cat2 = Cat("Сірко", 5, HealthStatus.SICK,    False)
    ex1  = Exotic("Кеша", 2, HealthStatus.HEALTHY, "Бразилія")

    for animal in (dog1, dog2, cat1, cat2, ex1):
        my_shelter.add_animal(animal)
    my_shelter.show_all()

    print("\n--- Демонстрація __add__ (постаріння на 4 роки) ---")
    older_dog = dog1 + 4
    print(f"  Оригінал : {dog1.get_info()}")
    print(f"  Новий    : {older_dog.get_info()}")

    print("\n--- Демонстрація __iter__ (сортування за віком) ---")
    for idx, animal in enumerate(my_shelter, 1):
        print(f"  {idx}. {animal.name} — {animal.age} р.")

    print(f"\n--- Демонстрація __len__ ---")
    print(f"  Кількість тварин у притулку: {len(my_shelter)}")

    print("\n--- QuarantineSession (Time-Out) ---")
    with QuarantineSession(dog2, timeout_seconds=2):
        print(f"  Під час карантину: {dog2.get_info()}")
        time.sleep(3)
    print(f"  Після карантину  : {dog2.get_info()}")