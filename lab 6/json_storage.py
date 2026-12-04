import os
import json
from exceptions import FileCorrupted, FileNotFound
from json_validator import validate_json_structure
from logged_decorator import logged


class JsonFileHandler:
    def __init__(self, filepath: str):
        if not os.path.exists(filepath):
            raise FileNotFound(f"Файл '{filepath}' не знайдено!")
        self.filepath = filepath

    @logged(FileCorrupted, mode="file")
    def read(self):
        try:
            with open(self.filepath, "r", encoding="utf-8") as file:
                raw_text = file.read()
            is_valid, message = validate_json_structure(raw_text)
            if not is_valid:
                raise FileCorrupted(f"Файл '{self.filepath}' пошкоджено: {message}")

            return json.loads(raw_text)
        except (OSError, UnboundLocalError, json.JSONDecodeError) as err:
            raise FileCorrupted(f"Не вдалося прочитати файл '{self.filepath}': {err}")

    @logged(FileCorrupted, mode="file")
    def write(self, data):
        try:
            with open(self.filepath, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
        except (OSError, TypeError, ValueError) as err:
            raise FileCorrupted(f"Не вдалося записати дані у файл '{self.filepath}': {err}")

    @logged(FileCorrupted, mode="file")
    def append(self, new_data):
        current_data = self.read()
        if isinstance(current_data, list):
            if isinstance(new_data, list):
                current_data.extend(new_data)
            else:
                current_data.append(new_data)
        elif isinstance(current_data, dict) and isinstance(new_data, dict):
            current_data.update(new_data)
        else:
            raise FileCorrupted(
                f"Неможливо дозаписати тип {type(new_data).__name__} у структуру {type(current_data).__name__}."
            )
        self.write(current_data)