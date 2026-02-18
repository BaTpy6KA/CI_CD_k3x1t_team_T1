import os
import tempfile
import logging
from pathlib import Path
from typing import Dict, Any
from src.core.repository_analyzer import RepositoryAnalyzer
from src.core.tech_detector import TechnologyDetector
from src.core.template_generator import TemplateGenerator

class AutoPipeGenerator:
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.analyzer = RepositoryAnalyzer()
        self.detector = TechnologyDetector()
        self.generator = TemplateGenerator() # переделать
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Загрузка конфигурации"""
        # В реальной реализации здесь будет чтение YAML файла
        return {
            # в Linux лучше так не делать
            "temp_dir": "/tmp/autopipe",
            "supported_ci": ["jenkins", "gitlab", "github"],
            # потом можно добавить возможность выбора ветки(все же разработка это не про 1 ветку)
            # и уж тем более не про master
            "default_branch": "master"
        }
    
    def generate_pipeline(self, repo_url: str, branch: str, ci_system: str = "gitlab", output_dir: str = ".") -> str:
        """Основной метод генерации пайплайна"""
        logging.info(f"Начинаем анализ репозитория: {repo_url}, ветка: {branch}") 
        # Создание временной директории
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                # 1. Клонирование и анализ репозитория
                repo_structure = self.analyzer.analyze_repository(repo_url, branch, temp_dir)
                if not isinstance(repo_structure, dict):
                    logging.error("Repository analysis failed - invalid structure")
                    raise ValueError("Repository analysis failed - invalid structure")
                
                # 2. Детекция технологического стека
                tech_stack = self.detector.detect_technologies(repo_structure)
                if not isinstance(tech_stack, dict):
                    logging.error("Technology detection failed - invalid tech stack")
                    raise ValueError("Technology detection failed - invalid tech stack")
                
                # 3. Генерация пайплайна
                pipeline_config = self.generator.generate_pipeline_config(tech_stack, ci_system)
                
                # 4. Сохранение результата
                output_path = self._save_pipeline(pipeline_config, ci_system, output_dir)
                
                logging.info(f"Пайплайн успешно сгенерирован: {output_path}")
                self._print_summary(tech_stack)
                
                return str(output_path)
                
            except Exception as e:
                logging.error(f"Ошибка при генерации пайплайна: {e}")
                return None
    
    def _save_pipeline(self, pipeline_config: str, ci_system: str, output_dir: str) -> Path:
        """Сохранение сгенерированного пайплайна"""
        output_path = Path(output_dir)
        
        if ci_system == "gitlab":
            filename = ".gitlab-ci.yml"
        elif ci_system == "github":
            filename = ".github-ci.yml"
        elif ci_system == "jenkins":
            filename = "Jenkinsfile"
        
        full_path = output_path / filename
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(pipeline_config)
        logging.info(f"Пайплайн сохранен: {full_path}") 
        return full_path
    
    def _print_summary(self, tech_stack: Dict[str, Any]) -> None:
        """Вывод сводки по анализу"""
        logging.info("\nРезультаты анализа:")
        logging.info(f"   Обнаруженные технологии: {', '.join(tech_stack.get('languages', []))}")
        logging.info(f"   Фреймворки: {', '.join(tech_stack.get('frameworks', []))}")
        logging.info(f"   Инструменты: {', '.join(tech_stack.get('tools', []))}")
