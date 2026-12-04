from exceptions import FileNotFound, FileCorrupted
from json_storage import JsonFileHandler
from logged_decorator import logged


# Окрема функція для демонстрації логування прямо в консоль (mode="console")
@logged(FileCorrupted, mode="console")
def check_console_log(storage):
    return storage.read()


def run_demo():
    demo_file = "demo_data.json"
    print("=== 1. Тест запису, читання та дозапису ===")

    # Створюємо порожній JSON-список і передаємо у наше сховище
    with open(demo_file, "w", encoding="utf-8") as f:
        f.write("[]")

    storage = JsonFileHandler(demo_file)
    storage.append({"event": "Старт тесту", "status": "OK"})
    storage.append({"event": "Перевірка запису", "status": "OK"})
    print("Вміст після append:", storage.read())

    print("\n=== 2. Тест FileNotFound (неіснуючий файл) ===")
    try:
        JsonFileHandler("ghost_file.json")
    except FileNotFound as err:
        print(f"Успішно перехоплено: {err}")

    print("\n=== 3. Тест FileCorrupted + Логер (file та console) ===")
    # Навмисно ламаємо JSON-файл (забираємо закриваючу дужку)
    with open(demo_file, "w", encoding="utf-8") as f:
        f.write('{"broken_json": [1, 2, 3}')

    # Спроба 1: read() має декоратор @logged(FileCorrupted, mode="file") -> запише в app_errors.txt
    try:
        storage.read()
    except FileCorrupted as err:
        print(f"Перехоплено помилку (записано у файл логів): {err}")

    # Спроба 2: виклик функції з @logged(..., mode="console") -> виведе лог у консоль
    try:
        check_console_log(storage)
    except FileCorrupted:
        print("Перехоплено помилку після виводу логу в консоль.")


if __name__ == "__main__":
    run_demo()