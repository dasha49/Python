import threading
import random
import time



class Warehouse:
    def __init__(self, name, meds, price_per_unit):
        self.name = name
        self.meds = meds
        self.price_per_unit = price_per_unit

        self.lock = threading.Lock()

        self.initial_meds = meds

        self.stolen = 0

        self.lost = 0

    # Метод спроби крадіжки
    def steal(self, amount):
       
        with self.lock:
            outcome = random.random()

            if outcome < 0.15:
                return "caught", 0

            amount = min(amount, self.meds)

            # 20% шанс втратити медикаменти
            if outcome < 0.35:
                self.meds -= amount
                self.lost += amount
                return "lost", amount

            # Успішна крадіжка
            self.meds -= amount
            self.stolen += amount

            return "success", amount


class Runner(threading.Thread):
    def __init__(self, warehouse, runner_name, verbose=True):
        super().__init__()

        self.warehouse = warehouse
        self.runner_name = runner_name
        self.verbose = verbose

        self.profit = 0

       
        self.stolen_total = 0
        self.lost_total = 0
        self.caught_count = 0

    # Метод, який виконується при запуску потоку
    def run(self):
       
        for attempt in range(1, 11):

           
            amount = random.randint(10, 30)

            result, quantity = self.warehouse.steal(amount)

            if result == "success":
                self.stolen_total += quantity
                self.profit += (
                    quantity * self.warehouse.price_per_unit
                )

            elif result == "lost":
                self.lost_total += quantity

            elif result == "caught":
                self.caught_count += 1

         
            progress = attempt * 10
            bar = "#" * (progress // 10) + "-" * (
                10 - progress // 10
            )

            
            if self.verbose:
                print(
                    f"{self.runner_name}: [{bar}] {progress}% "
                    f"| Спроба {attempt}/10"
                )
                time.sleep(random.uniform(0.1, 0.5))


# Функція запуску симуляції
def run_simulation(verbose=True):

    warehouses = []

    for i in range(1, 6):
        warehouse = Warehouse(
            name=f"Склад {i}",
            meds=random.randint(100, 300),
            price_per_unit=random.randint(5, 20)
        )

        warehouses.append(warehouse)

    runners = []

    for i, warehouse in enumerate(warehouses, start=1):
        runner = Runner(
            warehouse,
            f"Бігунок {i}",
            verbose=verbose
        )

        runners.append(runner)

    for runner in runners:
        runner.start()

    for runner in runners:
        runner.join()


    for warehouse in warehouses:

        assert warehouse.meds >= 0

        assert (
            warehouse.initial_meds
            == warehouse.meds
            + warehouse.stolen
            + warehouse.lost
        )

    total_profit = sum(
        runner.profit for runner in runners
    )

    # Перевірка правильності прибутку
    assert total_profit == sum(
        warehouse.stolen * warehouse.price_per_unit
        for warehouse in warehouses
    )

    if verbose:
        print("\n" + "=" * 60)
        print("ФІНАЛЬНИЙ ЗВІТ")
        print("=" * 60)

        for warehouse in warehouses:
            print(f"\n{warehouse.name}")
            print(f"Початкова кількість: {warehouse.initial_meds}")
            print(f"Залишилось: {warehouse.meds}")
            print(f"Успішно вкрадено: {warehouse.stolen}")
            print(f"Втрачено: {warehouse.lost}")
            print(f"Ціна за одиницю: {warehouse.price_per_unit}")

        print("\nПрибуток кожного бігунка:")

        for runner in runners:
            print(
                f"{runner.runner_name}: "
                f"{runner.profit} грн | "
                f"Вкрадено: {runner.stolen_total} | "
                f"Втрачено: {runner.lost_total} | "
                f"Спіймано: {runner.caught_count}"
            )

        print(f"\nЗАГАЛЬНИЙ ПРИБУТОК: {total_profit} грн")

    return total_profit


# Головна частина програми
if __name__ == "__main__":

    print("ЗАПУСК СИМУЛЯЦІЇ\n")

  
    run_simulation(verbose=True)

    print("\nПеревіряємо симуляцію ще 100 разів...")

    # 100 додаткових тихих перевірок
    for i in range(100):
        run_simulation(verbose=False)

    print("\nУСПІХ! 100 симуляцій пройшли перевірку.")
    print("Усі інваріанти залишилися правильними.")
