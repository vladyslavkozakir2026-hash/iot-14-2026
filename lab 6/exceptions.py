class FileNotFound(Exception):
    """Виняток, коли файл не знайдено за вказаним шляхом"""
    pass

class FileCorrupted (Exception):
    """Виняток, коли файл пошкоджено або виникла помилка читання/запису"""
    pass