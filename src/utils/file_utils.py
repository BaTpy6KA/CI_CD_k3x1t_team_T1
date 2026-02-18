import os
import yaml
import json
from pathlib import Path
from typing import Dict, Any

class FileUtils:
    @staticmethod
    def read_yaml(file_path: str) -> Dict[str, Any]:
        """Чтение YAML файла"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return yaml.safe_load(file) or {}
        except Exception as e:
            print(f"Error reading YAML file {file_path}: {e}")
            return {}

    @staticmethod
    def read_json(file_path: str) -> Dict[str, Any]:
        """Чтение JSON файла"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception as e:
            print(f"Error reading JSON file {file_path}: {e}")
            return {}

    @staticmethod
    def file_exists(file_path: str) -> bool:
        """Проверка существования файла"""
        return os.path.exists(file_path)

    @staticmethod
    def find_files_by_pattern(directory: str, pattern: str) -> list:
        """Поиск файлов по шаблону"""
        path = Path(directory)
        return [str(p) for p in path.rglob(pattern)]