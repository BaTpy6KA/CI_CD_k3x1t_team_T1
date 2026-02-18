from typing import Dict, List
from src.templates.gitlab_templates import GitLabTemplates
from src.templates.jenkins_templates import JenkinsTemplates
from src.templates.github_templates import GitHubTemplates

class TemplateGenerator:
    def __init__(self):
        self.templates = {
            "gitlab": GitLabTemplates(),
            "jenkins": JenkinsTemplates(),
            "github": GitHubTemplates()
        }
    
    def generate_pipeline_config(self, tech_stack: Dict, ci_system: str) -> str:
        """Генерация конфигурации пайплайна"""
        
        template_engine = self.templates.get(ci_system)
        if not template_engine:
            raise ValueError(f"Неподдерживаемая CI система: {ci_system}")
        
        # Определение этапов пайплайна на основе технологического стека
        stages = self._define_pipeline_stages(tech_stack)
        
        # Генерация пайплайна
        pipeline_config = template_engine.generate_pipeline(tech_stack, stages)
        
        return pipeline_config
    
    def _define_pipeline_stages(self, tech_stack: Dict) -> List[Dict]:
        """Определение этапов пайплайна"""
        stages = []
        
        languages = tech_stack.get("languages", [])
        tools = tech_stack.get("tools", [])
        
        # Этап установки зависимостей
        stages.append({
            "name": "install",
            "dependencies": True
        })
        
        # Этап тестирования
        if any(lang in languages for lang in ["python", "javascript", "java"]):
            stages.append({
                "name": "test",
                "testing": True
            })
        
        # Этап сборки
        if "docker" in tools:
            stages.append({
                "name": "build",
                "docker_build": True
            })
        
        # Этап развертывания
        if any(tool in tools for tool in ["kubernetes", "terraform"]):
            stages.append({
                "name": "deploy",
                "deployment": True
            })
        
        return stages
