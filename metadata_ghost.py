import os
import subprocess
import json
import tempfile
from datetime import datetime

COLOR_CODE = {
    "RESET": "\033[0m", "UNDERLINE": "\033[04m", "GREEN": "\033[32m", 
    "YELLOW": "\033[93m", "RED": "\033[31m", "CYAN": "\033[36m", 
    "BOLD": "\033[01m", "PINK": "\033[95m", "URL_L": "\033[36m", 
    "LI_G": "\033[92m", "F_CL": "\033[0m", "DARK": "\033[90m"
}

class MetadataGhost:
    def __init__(self):
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.pdf', '.docx', '.pptx', '.xlsx', '.mp3', '.mp4']
        self.check_metaghost_installation()
    
    def check_metaghost_installation(self):
        """Проверяет установлен ли MetaGhost"""
        try:
            result = subprocess.run(['python3', '-c', 'import metaghost'], capture_output=True, text=True)
            if result.returncode != 0:
                self.install_metaghost()
        except Exception as e:
            print(f'{COLOR_CODE["YELLOW"]}[!] MetaGhost не найден: {e}{COLOR_CODE["RESET"]}')
            self.install_metaghost()
    
    def install_metaghost(self):
        """Устанавливает MetaGhost если не установлен"""
        print(f'{COLOR_CODE["YELLOW"]}[!] MetaGhost не найден, пытаюсь установить...{COLOR_CODE["RESET"]}')
        try:
            # Клонируем репозиторий
            clone_cmd = ['git', 'clone', 'https://github.com/hackops-academy/MetaGhost.git', '/tmp/MetaGhost']
            subprocess.run(clone_cmd, check=True, capture_output=True)
            
            # Устанавливаем зависимости
            setup_cmd = ['pip3', 'install', '-r', '/tmp/MetaGhost/requirements.txt']
            subprocess.run(setup_cmd, check=True, capture_output=True)
            
            # Устанавливаем сам пакет
            install_cmd = ['pip3', 'install', '/tmp/MetaGhost']
            subprocess.run(install_cmd, check=True, capture_output=True)
            
            print(f'{COLOR_CODE["GREEN"]}[+] MetaGhost успешно установлен!{COLOR_CODE["RESET"]}')
        except subprocess.CalledProcessError as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка установки MetaGhost: {e}{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["YELLOW"]}[!] Установите вручную: git clone https://github.com/hackops-academy/MetaGhost.git{COLOR_CODE["RESET"]}')
    
    def analyze_file(self, file_path):
        """Анализирует метаданные файла"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Анализ файла: {file_path}{COLOR_CODE["RESET"]}')
        
        # Проверяем существование файла
        if not os.path.exists(file_path):
            print(f'{COLOR_CODE["RED"]}[!] Файл не найден!{COLOR_CODE["RESET"]}')
            return
        
        # Проверяем формат файла
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in self.supported_formats:
            print(f'{COLOR_CODE["YELLOW"]}[!] Формат {file_ext} может не поддерживаться{COLOR_CODE["RESET"]}')
        
        file_size = os.path.getsize(file_path)
        file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
        
        print(f'{COLOR_CODE["CYAN"]}[*] Размер файла: {self.format_file_size(file_size)}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}[*] Дата изменения: {file_mtime}{COLOR_CODE["RESET"]}')
        
        try:
            # Пытаемся использовать MetaGhost
            self.use_metaghost(file_path)
        except Exception as e:
            print(f'{COLOR_CODE["YELLOW"]}[!] MetaGhost не сработал, использую альтернативные методы...{COLOR_CODE["RESET"]}')
            self.alternative_metadata_analysis(file_path)
    
    def use_metaghost(self, file_path):
        """Использует MetaGhost для анализа"""
        print(f'\n{COLOR_CODE["GREEN"]}[*] Использую MetaGhost для анализа...{COLOR_CODE["RESET"]}')
        
        try:
            # Импортируем MetaGhost
            from metaghost.metadata_extractor import MetadataExtractor
            
            extractor = MetadataExtractor()
            metadata = extractor.extract_metadata(file_path)
            
            self.display_metadata(metadata, "META GHOST RESULTS")
            
        except ImportError:
            print(f'{COLOR_CODE["RED"]}[!] Не удалось импортировать MetaGhost{COLOR_CODE["RESET"]}')
            self.alternative_metadata_analysis(file_path)
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка MetaGhost: {e}{COLOR_CODE["RESET"]}')
            self.alternative_metadata_analysis(file_path)
    
    def alternative_metadata_analysis(self, file_path):
        """Альтернативный анализ метаданных"""
        print(f'\n{COLOR_CODE["YELLOW"]}[*] Альтернативный анализ метаданных...{COLOR_CODE["RESET"]}')
        
        file_ext = os.path.splitext(file_path)[1].lower()
        metadata = {}
        
        # Используем exiftool если доступен
        if self.check_exiftool():
            metadata.update(self.use_exiftool(file_path))
        
        # Анализ в зависимости от типа файла
        if file_ext in ['.jpg', '.jpeg', '.png']:
            metadata.update(self.analyze_image_metadata(file_path))
        elif file_ext == '.pdf':
            metadata.update(self.analyze_pdf_metadata(file_path))
        elif file_ext in ['.docx', '.pptx', '.xlsx']:
            metadata.update(self.analyze_office_metadata(file_path))
        
        self.display_metadata(metadata, "ALTERNATIVE METADATA ANALYSIS")
    
    def check_exiftool(self):
        """Проверяет установлен ли exiftool"""
        try:
            subprocess.run(['exiftool', '-ver'], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f'{COLOR_CODE["YELLOW"]}[!] exiftool не установлен{COLOR_CODE["RESET"]}')
            return False
    
    def use_exiftool(self, file_path):
        """Использует exiftool для анализа"""
        print(f'{COLOR_CODE["CYAN"]}[*] Использую exiftool...{COLOR_CODE["RESET"]}')
        
        try:
            result = subprocess.run(['exiftool', '-j', file_path], capture_output=True, text=True, check=True)
            metadata = json.loads(result.stdout)[0] if result.stdout else {}
            
            # Фильтруем важные поля
            important_fields = {
                'GPS': 'Координаты GPS',
                'CreateDate': 'Дата создания',
                'ModifyDate': 'Дата изменения', 
                'Software': 'Программное обеспечение',
                'Author': 'Автор',
                'Creator': 'Создатель',
                'Producer': 'Производитель',
                'Title': 'Заголовок',
                'Subject': 'Тема',
                'Keywords': 'Ключевые слова',
                'CameraModel': 'Модель камеры',
                'Make': 'Производитель камеры'
            }
            
            filtered_metadata = {}
            for key, value in metadata.items():
                for field, description in important_fields.items():
                    if field.lower() in key.lower():
                        filtered_metadata[description] = value
                        break
            
            return filtered_metadata
            
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка exiftool: {e}{COLOR_CODE["RESET"]}')
            return {}
    
    def analyze_image_metadata(self, file_path):
        """Анализирует метаданные изображений"""
        metadata = {}
        print(f'{COLOR_CODE["CYAN"]}[*] Анализ EXIF данных изображения...{COLOR_CODE["RESET"]}')
        
        try:
            from PIL import Image
            from PIL.ExifTags import TAGS
            
            image = Image.open(file_path)
            exifdata = image.getexif()
            
            for tag_id, value in exifdata.items():
                tag = TAGS.get(tag_id, tag_id)
                
                # Важные EXIF теги
                important_tags = [
                    'DateTime', 'DateTimeOriginal', 'DateTimeDigitized',
                    'Make', 'Model', 'Software', 'Artist', 'Copyright',
                    'GPSInfo', 'ExposureTime', 'FNumber', 'ISOSpeedRatings',
                    'FocalLength'
                ]
                
                if tag in important_tags:
                    metadata[tag] = str(value)
                    
        except ImportError:
            print(f'{COLOR_CODE["YELLOW"]}[!] PIL не установлен{COLOR_CODE["RESET"]}')
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка анализа изображения: {e}{COLOR_CODE["RESET"]}')
        
        return metadata
    
    def analyze_pdf_metadata(self, file_path):
        """Анализирует метаданные PDF"""
        metadata = {}
        print(f'{COLOR_CODE["CYAN"]}[*] Анализ метаданных PDF...{COLOR_CODE["RESET"]}')
        
        try:
            import PyPDF2
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                pdf_info = pdf_reader.metadata
                
                if pdf_info:
                    for key, value in pdf_info.items():
                        clean_key = key.replace('/', '')
                        metadata[clean_key] = value
                        
        except ImportError:
            print(f'{COLOR_CODE["YELLOW"]}[!] PyPDF2 не установлен{COLOR_CODE["RESET"]}')
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка анализа PDF: {e}{COLOR_CODE["RESET"]}')
        
        return metadata
    
    def analyze_office_metadata(self, file_path):
        """Анализирует метаданные Office документов"""
        metadata = {}
        print(f'{COLOR_CODE["CYAN"]}[*] Анализ метаданных Office...{COLOR_CODE["RESET"]}')
        
        try:
            from oletools.olevba import VBA_Parser
            
            vbaparser = VBA_Parser(file_path)
            if vbaparser.detect_vba_macros():
                metadata['VBA_Macros'] = 'Обнаружены макросы VBA'
                
                for (filename, stream_path, vba_filename, vba_code) in vbaparser.extract_macros():
                    metadata[f'Macro_{vba_filename}'] = f'Найден в {filename}'
                    
            vbaparser.close()
            
        except ImportError:
            print(f'{COLOR_CODE["YELLOW"]}[!] oletools не установлен{COLOR_CODE["RESET"]}')
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка анализа Office: {e}{COLOR_CODE["RESET"]}')
        
        return metadata
    
    def display_metadata(self, metadata, title):
        """Отображает метаданные в красивом формате"""
        print(f'\n{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}[{title}]{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        
        if not metadata:
            print(f'{COLOR_CODE["YELLOW"]}[!] Метаданные не найдены{COLOR_CODE["RESET"]}')
            return
        
        for key, value in metadata.items():
            if value and str(value).strip():
                # Определяем иконку в зависимости от типа данных
                icon = "🔍"
                if 'GPS' in key or 'Location' in key:
                    icon = "📍"
                elif 'Date' in key or 'Time' in key:
                    icon = "📅"
                elif 'Author' in key or 'Creator' in key:
                    icon = "👤"
                elif 'Camera' in key:
                    icon = "📷"
                elif 'Software' in key:
                    icon = "💻"
                
                print(f'{COLOR_CODE["CYAN"]}{icon} {key}:{COLOR_CODE["RESET"]} {COLOR_CODE["GREEN"]}{value}{COLOR_CODE["RESET"]}')
    
    def format_file_size(self, size_bytes):
        """Форматирует размер файла в читаемый вид"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"

if __name__ == "__main__":
    ghost = MetadataGhost()
    ghost.analyze_file("test.jpg")