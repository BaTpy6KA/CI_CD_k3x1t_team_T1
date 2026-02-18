import os
import subprocess
import logging
from pathlib import Path
from typing import Dict, List

class RepositoryAnalyzer:
    def __init__(self):
        self.ignored_dirs = {'.git', '__pycache__', 'node_modules', '.idea', '.vscode'}
    
    def analyze_repository(self, repo_url: str, branch: str, temp_dir: str) -> Dict:
        """Анализ структуры репозитория"""
        
        repo_path = self._clone_repository(repo_url, branch, temp_dir)
        
        if not repo_path:
            raise Exception("Не удалось клонировать репозиторий")
        
        return {
            "structure": self._scan_directory_structure(repo_path),
            "files": self._find_config_files(repo_path),
            "dependencies": self._find_dependency_files(repo_path),
            "root_path": repo_path
        }
    
    def _clone_repository(self, repo_url: str, branch: str, temp_dir: str) -> str:
        """Клонирование репозитория"""
        logging.info("Клонируем репозиторий")
        try:
            repo_name = repo_url.split('/')[-1].replace('.git', '')
            repo_path = os.path.join(temp_dir, repo_name)
            
            result = subprocess.run(
                ['git', 'clone', repo_url, '-b', branch, repo_path],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                logging.info(f"Репозиторий успешно склонирован!")
                return repo_path
            else:
                logging.error(f"Ошибка клонирования: {result.stderr}.")
                return None
                
        except Exception as e:
            logging.error(f"Произошло исключение при клонировании: {e}.")
            return None
    
    def _scan_directory_structure(self, repo_path: str) -> List[str]:
        """Сканирование структуры директорий"""
        logging.info("Начинаем сканирование репозитория.")
        structure = []
        
        for root, dirs, files in os.walk(repo_path):
            # Игнорируем системные директории
            dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
            
            relative_path = os.path.relpath(root, repo_path)
            if relative_path != '.':
                structure.append(relative_path)
            
            for file in files:
                file_path = os.path.join(relative_path, file)
                structure.append(file_path)
        logging.info("Сканирование репозитория завершено.")
        return structure
    
    def _find_config_files(self, repo_path: str) -> Dict[str, str]:
        """Поиск конфигурационных файлов"""
        config_patterns = {
            'docker': ['Dockerfile', 'docker-compose.yml', 'docker-compose.yaml'],
            'ci_cd': ['.gitlab-ci.yml', '.github/workflows/', 'Jenkinsfile', '.travis.yml'],
            'package': ['package.json', 'requirements.txt', 'pom.xml', 'build.gradle', 'Cargo.toml'],
            'config': ['.env', 'config.yaml', 'config.yml', 'settings.py', 'application.properties']
        }
        
        found_files = {}

        logging.info("Начинаем поиск конфигурационных файлов.")
        for config_type, patterns in config_patterns.items():
            found_files[config_type] = []
            for pattern in patterns:
                if pattern.endswith('/'):
                    # Поиск директорий
                    dir_path = os.path.join(repo_path, pattern[:-1])
                    if os.path.exists(dir_path):
                        found_files[config_type].append(pattern)
                else:
                    # Поиск файлов
                    file_path = os.path.join(repo_path, pattern)
                    if os.path.exists(file_path):
                        found_files[config_type].append(pattern)
         
        logging.info("Поиск конфигурационных файлов завершен.")
        return found_files
    
    def _find_dependency_files(self, repo_path: str) -> List[str]:
        """Поиск файлов зависимостей"""
        dependency_files = []
        logging.info("Поиск файлов зависимостей.")

        for root, dirs, files in os.walk(repo_path):
            for file in files:
                if self._is_dependency_file(file):
                    dependency_files.append(os.path.join(root, file))
        logging.info("Поиск файлов зависимостей завершен.") 
        return dependency_files
    
    def _is_dependency_file(self, filename: str) -> bool:
        """Проверка, является ли файл файлом зависимостей"""
        dependency_patterns = [
            'package.json', 'requirements.txt', 'pom.xml', 'build.gradle',
            'Cargo.toml', 'go.mod', 'composer.json', 'Gemfile',
            'pyproject.toml', 'yarn.lock', 'package-lock.json'
        ]
        
        return filename in dependency_patterns
