import logging
import argparse
from src.main import AutoPipeGenerator

if __name__ == '__main__':
    py_logger = logging.getLogger(__name__)
    logging.basicConfig(
        level=logging.INFO,
        format="%(name)s %(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                filename='py_log.log',
                encoding='utf-8'
            )
        ]
    )
    
    parser = argparse.ArgumentParser(description='AutoPipe Generator - Генератор CI/CD пайплайнов')
    parser.add_argument('repo_url', help='URL Git репозитория')
    parser.add_argument('--branch', '-b', help='Ветка репозитория', default='master')
    parser.add_argument(
        '--ci',
        choices=['jenkins', 'gitlab', 'github'], # мб убрать
        default='gitlab', help='Целевая CI/CD система'
    )
    parser.add_argument('--output', '-o', default='.', help='Директория для сохранения')
    
    args = parser.parse_args()
    
    
    # Создание генератора
    generator = AutoPipeGenerator()
    # Генерация пайплайна для репозитория
    pipeline_path = generator.generate_pipeline(
        repo_url = args.repo_url,
        branch = args.branch,
        ci_system = args.ci,
        output_dir = args.output
    )

    if not pipeline_path:
        logging.critical("Не удалось сгенерировать pipeline")
        exit(1)

    logging.info(f"Пайплайн сохранен в: {pipeline_path}")
