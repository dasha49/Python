"""Блокнот Барахольщика: облік речей та їхньої вартості."""

from dataclasses import dataclass, field
from enum import Enum
from datetime import date
from pathlib import Path
import csv


class Condition(str, Enum):
    NEW = "новий"
    USED = "уживаний"
    BROKEN = "зламаний"


CONDITION_COEFFICIENTS = {
    Condition.NEW: 1.0,
    Condition.USED: 0.7,
    Condition.BROKEN: 0.2,
}


@dataclass
class Item:
    name: str
    category: str
    quantity: int
    value: float
    condition: Condition
    location: str
    added_date: str = field(default_factory=lambda: date.today().isoformat(),
                            compare=False)

    def total_value(self) -> float:
        """Повертає вартість усіх одиниць з урахуванням стану."""
        return self.quantity * self.value * CONDITION_COEFFICIENTS[self.condition]

    def __str__(self) -> str:
        # Формат залишено таким самим, як у старому звіті.
        return (f"{self.location} | {self.name} | {self.quantity} шт | "
                f"{round(self.total_value(), 2)}")


@dataclass
class Inventory:
    items: list[Item] = field(default_factory=list)

    def add_item(self, item: Item) -> None:
        if self.find_item(item.name) is not None:
            raise ValueError(f"Предмет з назвою '{item.name}' вже є на складі")
        self.items.append(item)

    def remove_item(self, name: str) -> bool:
        item = self.find_item(name)
        if item is None:
            return False
        self.items.remove(item)
        return True

    def find_item(self, name: str) -> Item | None:
        for item in self.items:
            if item.name == name:
                return item
        return None

    def find_by_category(self, category: str) -> list[Item]:
        return [item for item in self.items if item.category == category]

    def total_inventory_value(self) -> float:
        return sum(item.total_value() for item in self.items)

    def filter_items(self, **criteria) -> list[Item]:
        """Фільтрує за будь-якою кількістю полів Item."""
        allowed_fields = {"name", "category", "quantity", "value",
                          "condition", "location", "added_date"}
        unknown = set(criteria) - allowed_fields
        if unknown:
            raise ValueError(f"Невідомі поля фільтра: {', '.join(sorted(unknown))}")
        return [
            item for item in self.items
            if all(getattr(item, key) == value for key, value in criteria.items())
        ]

    def sorted_items(self, order: bool = False) -> list[Item]:
        """order=True: категорія, потім ціна від меншої до більшої."""
        if order:
            return sorted(self.items, key=lambda item: (item.category, item.value))
        # Старий звіт сортував за місцем зберігання.
        return sorted(self.items, key=lambda item: item.location)

    def save_to_csv(self, filename: str | Path) -> None:
        with open(filename, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter=";")
            for item in self.items:
                writer.writerow([
                    item.name, item.category, item.quantity, item.value,
                    item.condition.value, item.location, item.added_date
                ])

    @classmethod
    def load_from_csv(cls, filename: str | Path) -> "Inventory":
        inventory = cls()
        with open(filename, "r", encoding="utf-8", newline="") as file:
            reader = csv.reader(file, delimiter=";")
            for line_number, row in enumerate(reader, start=1):
                if not row:
                    continue
                if len(row) not in (6, 7):
                    raise ValueError(f"Рядок {line_number}: очікується 6 або 7 полів")
                try:
                    condition = Condition(row[4])
                    item = Item(
                        name=row[0],
                        category=row[1],
                        quantity=int(row[2]),
                        value=float(row[3]),
                        condition=condition,
                        location=row[5],
                        added_date=row[6] if len(row) == 7 else date.today().isoformat(),
                    )
                except (ValueError, TypeError) as error:
                    raise ValueError(f"Помилка в рядку {line_number}: {error}") from error
                inventory.add_item(item)
        return inventory

    def export_summary(self) -> str:
        counts: dict[str, int] = {}
        for item in self.items:
            counts[item.category] = counts.get(item.category, 0) + item.quantity
        return "\n".join(
            f"{category}: {quantity}"
            for category, quantity in sorted(counts.items())
        )


def report_text(inventory: Inventory) -> str:
    """Формує звіт у старому форматі, не друкуючи його."""
    lines = [f"Барахла: {len(inventory.items)}"]
    for item in inventory.sorted_items():
        lines.append(str(item))
    lines.append(f"Разом: {round(inventory.total_inventory_value(), 2)}")
    return "\n".join(lines)


def zvit(filename: str = "barakhlo.csv") -> None:
    inventory = Inventory.load_from_csv(filename)
    print(report_text(inventory))


if __name__ == "__main__":
    zvit()
