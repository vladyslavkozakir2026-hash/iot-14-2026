import logging  # для запису помилок
from functools import wraps  # зберегти ім'я декорованого методу


def logged(exception, mode="console", log_file="app_errors.txt"): #Якщо ж вилетить якась зовсім інша, стороння помилка — декоратор її не чіпатиме.
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(f"{func.__name__}_{mode}") # дістаєм/створюєм об'єкт логер за ім'ям НАПРИКЛАД read_file
            logger.setLevel(logging.ERROR)
            logger.handlers.clear()

            formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

            if mode == "console":
                handler = logging.StreamHandler()
            elif mode == "file":
                handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
            else:
                raise ValueError("Невідомий режим логування! Виберіть 'console' або 'file'.")

            handler.setFormatter(formatter)
            logger.addHandler(handler)

            try:
                return func(*args, **kwargs)
            except exception as err:
                logger.error(f"Помилка у методі '{func.__name__}': {err}") #тут заповнюється (message)s
                raise

        return wrapper

    return decorator






# Який клас помилки(?) #mode- куди записуєм, сonsole- за замовчуванням, помилка друкується в термінал
