import json
import os
from pathlib import Path
from typing import Dict, List

class TechnologyDetector:
    def __init__(self, patterns_file="config/tech_patterns.json"):
        self.patterns = self._load_patterns(patterns_file)
    
    def _load_patterns(self, patterns_file: str) -> Dict:
        """Загрузка паттернов для детекции технологий"""
        
        with open('src/core/tech_patterns.json') as file:
            data = json.load(file)
        return data
    
    def detect_technologies(self, repo_structure: Dict) -> Dict:
        """Детекция технологического стека"""
        
        structure = repo_structure.get("structure", [])
        files = repo_structure.get("files", {})
        
        detected = {
            "languages": self._detect_languages(structure, files),
            "frameworks": self._detect_frameworks(structure, files),
            "tools": self._detect_tools(structure, files),
            "dependencies": self._analyze_dependencies(repo_structure)
        }
        
        return detected
    
    def _detect_languages(self, structure: List[str], files: Dict) -> List[str]:
        """Детекция языков программирования"""
        detected_languages = []
        
        for lang, patterns in self.patterns["languages"].items():
            if self._matches_patterns(structure, patterns):
                detected_languages.append(lang)
        
        return detected_languages
    
    def _detect_frameworks(self, structure: List[str], files: Dict) -> List[str]:
        """Детекция фреймворков"""
        detected_frameworks = []
        
        for framework, patterns in self.patterns["frameworks"].items():
            if self._matches_patterns(structure, patterns):
                detected_frameworks.append(framework)
        
        return detected_frameworks
    
    def _detect_tools(self, structure: List[str], files: Dict) -> List[str]:
        """Детекция инструментов"""
        detected_tools = []
        
        for tool, patterns in self.patterns["tools"].items():
            if self._matches_patterns(structure, patterns):
                detected_tools.append(tool)
        
        return detected_tools
    
    def _matches_patterns(self, structure: List[str], patterns: List[str]) -> bool:
        """Проверка соответствия паттернам"""
        for pattern in patterns:
            if any(self._match_pattern(item, pattern) for item in structure):
                return True
        return False
    
    def _match_pattern(self, path: str, pattern: str) -> bool:
        """Проверка соответствия пути паттерну"""
        if pattern.endswith('/'):  # Директория
            return path.startswith(pattern[:-1]) or path == pattern[:-1]
        elif '*' in pattern:  # Wildcard
            from fnmatch import fnmatch
            return fnmatch(path, pattern)
        else:  # Точное совпадение
            return path == pattern
    
    def _analyze_dependencies(self, repo_structure: Dict) -> Dict:
        """Анализ зависимостей проекта"""
        dependencies = {}
        root_path = repo_structure.get("root_path", "")
        
        # Анализ package.json для Node.js
        package_json_path = os.path.join(root_path, "package.json")
        if os.path.exists(package_json_path):
            try:
                with open(package_json_path, 'r') as f:
                    package_data = json.load(f)
                    dependencies["node"] = {
                        "dependencies": list(package_data.get("dependencies", {}).keys()),
                        "devDependencies": list(package_data.get("devDependencies", {}).keys())
                    }
            except:
                pass
        
        # Анализ requirements.txt для Python
        requirements_path = os.path.join(root_path, "requirements.txt")
        if os.path.exists(requirements_path):
            try:
                with open(requirements_path, 'r') as f:
                    python_deps = []
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            dep = line.split('==')[0].split('>=')[0]
                            python_deps.append(dep)
                    dependencies["python"] = python_deps
            except:
                pass
        
        return dependencies
