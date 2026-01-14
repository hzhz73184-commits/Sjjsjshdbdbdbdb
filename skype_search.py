import os
import subprocess
import json
import tempfile
import requests
from datetime import datetime

COLOR_CODE = {
    "RESET": "\033[0m", "UNDERLINE": "\033[04m", "GREEN": "\033[32m", 
    "YELLOW": "\033[93m", "RED": "\033[31m", "CYAN": "\033[36m", 
    "BOLD": "\033[01m", "PINK": "\033[95m", "URL_L": "\033[36m", 
    "LI_G": "\033[92m", "F_CL": "\033[0m", "DARK": "\033[90m"
}

class SkypeSearcher:
    def __init__(self):
        self.check_skypesearch_installation()
    
    def check_skypesearch_installation(self):
        """Проверяет установлен ли SkypeSearch"""
        try:
            # Проверяем доступность репозитория
            result = subprocess.run(['python3', '-c', 'import SkypeSearch'], capture_output=True, text=True)
            if result.returncode != 0:
                self.install_skypesearch()
        except Exception as e:
            print(f'{COLOR_CODE["YELLOW"]}[!] SkypeSearch не найден: {e}{COLOR_CODE["RESET"]}')
            self.install_skypesearch()
    
    def install_skypesearch(self):
        """Устанавливает SkypeSearch если не установлен"""
        print(f'{COLOR_CODE["YELLOW"]}[!] SkypeSearch не найден, пытаюсь установить...{COLOR_CODE["RESET"]}')
        try:
            # Клонируем репозиторий
            clone_cmd = ['git', 'clone', 'https://github.com/8C/SkypeSearch.git', '/tmp/SkypeSearch']
            subprocess.run(clone_cmd, check=True, capture_output=True)
            
            # Устанавливаем зависимости
            if os.path.exists('/tmp/SkypeSearch/requirements.txt'):
                setup_cmd = ['pip3', 'install', '-r', '/tmp/SkypeSearch/requirements.txt']
                subprocess.run(setup_cmd, check=True, capture_output=True)
            
            # Добавляем в PYTHONPATH
            os.environ['PYTHONPATH'] = '/tmp/SkypeSearch:' + os.environ.get('PYTHONPATH', '')
            
            print(f'{COLOR_CODE["GREEN"]}[+] SkypeSearch успешно установлен!{COLOR_CODE["RESET"]}')
        except subprocess.CalledProcessError as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка установки SkypeSearch: {e}{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["YELLOW"]}[!] Установите вручную: git clone https://github.com/8C/SkypeSearch.git{COLOR_CODE["RESET"]}')
    
    def search_by_username(self, username):
        """Поиск по Skype username"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Поиск Skype пользователя: {username}{COLOR_CODE["RESET"]}')
        
        try:
            # Пытаемся использовать SkypeSearch
            from SkypeSearch.skype_search import SkypeSearch
            
            searcher = SkypeSearch()
            results = searcher.search_username(username)
            
            self.display_skype_results(results, f"SKYPE ПОИСК ПО USERNAME: {username}")
            
        except ImportError:
            print(f'{COLOR_CODE["RED"]}[!] Не удалось импортировать SkypeSearch{COLOR_CODE["RESET"]}')
            self.alternative_skype_search(username, "username")
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка SkypeSearch: {e}{COLOR_CODE["RESET"]}')
            self.alternative_skype_search(username, "username")
    
    def search_by_email(self, email):
        """Поиск по email"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Поиск Skype по email: {email}{COLOR_CODE["RESET"]}')
        
        try:
            from SkypeSearch.skype_search import SkypeSearch
            
            searcher = SkypeSearch()
            results = searcher.search_email(email)
            
            self.display_skype_results(results, f"SKYPE ПОИСК ПО EMAIL: {email}")
            
        except ImportError:
            print(f'{COLOR_CODE["RED"]}[!] Не удалось импортировать SkypeSearch{COLOR_CODE["RESET"]}')
            self.alternative_skype_search(email, "email")
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка SkypeSearch: {e}{COLOR_CODE["RESET"]}')
            self.alternative_skype_search(email, "email")
    
    def search_by_name(self, name):
        """Поиск по имени"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Поиск Skype по имени: {name}{COLOR_CODE["RESET"]}')
        
        try:
            from SkypeSearch.skype_search import SkypeSearch
            
            searcher = SkypeSearch()
            results = searcher.search_name(name)
            
            self.display_skype_results(results, f"SKYPE ПОИСК ПО ИМЕНИ: {name}")
            
        except ImportError:
            print(f'{COLOR_CODE["RED"]}[!] Не удалось импортировать SkypeSearch{COLOR_CODE["RESET"]}')
            self.alternative_skype_search(name, "name")
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка SkypeSearch: {e}{COLOR_CODE["RESET"]}')
            self.alternative_skype_search(name, "name")
    
    def display_skype_results(self, results, title):
        """Отображает результаты поиска Skype"""
        print(f'\n{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}[{title}]{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        
        if not results:
            print(f'{COLOR_CODE["YELLOW"]}[!] Результаты не найдены{COLOR_CODE["RESET"]}')
            return
        
        if isinstance(results, list):
            for i, result in enumerate(results, 1):
                self.display_single_result(result, i)
        elif isinstance(results, dict):
            self.display_single_result(results, 1)
        else:
            print(f'{COLOR_CODE["CYAN"]}{results}{COLOR_CODE["RESET"]}')
    
    def display_single_result(self, result, index):
        """Отображает один результат"""
        print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}┌── РЕЗУЛЬТАТ #{index}{COLOR_CODE["RESET"]}')
        
        # Основная информация
        if 'username' in result:
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} 👤 {COLOR_CODE["GREEN"]}Username:{COLOR_CODE["RESET"]} {result["username"]}')
        if 'display_name' in result:
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} 🏷️  {COLOR_CODE["GREEN"]}Display Name:{COLOR_CODE["RESET"]} {result["display_name"]}')
        if 'email' in result:
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} 📧 {COLOR_CODE["GREEN"]}Email:{COLOR_CODE["RESET"]} {result["email"]}')
        if 'phone' in result:
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} 📱 {COLOR_CODE["GREEN"]}Phone:{COLOR_CODE["RESET"]} {result["phone"]}')
        if 'location' in result:
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} 📍 {COLOR_CODE["GREEN"]}Location:{COLOR_CODE["RESET"]} {result["location"]}')
        if 'country' in result:
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} 🌎 {COLOR_CODE["GREEN"]}Country:{COLOR_CODE["RESET"]} {result["country"]}')
        
        # Дополнительная информация
        if 'about' in result:
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} 📝 {COLOR_CODE["GREEN"]}About:{COLOR_CODE["RESET"]} {result["about"]}')
        if 'profile_url' in result:
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} 🔗 {COLOR_CODE["GREEN"]}Profile URL:{COLOR_CODE["RESET"]} {result["profile_url"]}')
        if 'avatar_url' in result:
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} 🖼️  {COLOR_CODE["GREEN"]}Avatar URL:{COLOR_CODE["RESET"]} {result["avatar_url"]}')
        
        # Статус
        if 'status' in result:
            status_icon = "🟢" if result['status'] == 'online' else "⚫"
            print(f'{COLOR_CODE["CYAN"]}│{COLOR_CODE["RESET"]} {status_icon} {COLOR_CODE["GREEN"]}Status:{COLOR_CODE["RESET"]} {result["status"]}')
        
        print(f'{COLOR_CODE["CYAN"]}└─────────────────────────────────────────────────{COLOR_CODE["RESET"]}')
    
    def alternative_skype_search(self, query, search_type):
        """Альтернативный поиск если SkypeSearch не работает"""
        print(f'\n{COLOR_CODE["YELLOW"]}{COLOR_CODE["BOLD"]}[АЛЬТЕРНАТИВНЫЙ ПОИСК SKYPE]{COLOR_CODE["RESET"]}')
        
        # Используем публичные API и методы
        if search_type == "username":
            self.search_skype_public_api(query, "username")
        elif search_type == "email":
            self.search_skype_public_api(query, "email")
        elif search_type == "name":
            self.search_skype_public_api(query, "name")
        
        # Дополнительные методы поиска
        self.skype_dork_search(query)
    
    def search_skype_public_api(self, query, search_type):
        """Поиск через публичные API"""
        print(f'{COLOR_CODE["CYAN"]}[*] Поиск через публичные API...{COLOR_CODE["RESET"]}')
        
        # Базовые URL для поиска Skype
        search_urls = {
            'username': f'https://api.skype.com/users/{query}/profile',
            'email': f'https://api.skype.com/users/emaillive:{query}/profile',
            'name': f'https://search.skype.com/api/search/v2/search?query={query}'
        }
        
        url = search_urls.get(search_type)
        if url:
            try:
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    self.display_skype_results(data, f"PUBLIC API RESULTS: {query}")
                else:
                    print(f'{COLOR_CODE["YELLOW"]}[!] API вернул статус: {response.status_code}{COLOR_CODE["RESET"]}')
            except Exception as e:
                print(f'{COLOR_CODE["RED"]}[!] Ошибка API запроса: {e}{COLOR_CODE["RESET"]}')
    
    def skype_dork_search(self, query):
        """Поиск через Google dorks для Skype"""
        print(f'{COLOR_CODE["CYAN"]}[*] Генерация Google dorks для Skype...{COLOR_CODE["RESET"]}')
        
        dorks = [
            f'site:skype.com "{query}"',
            f'site:live.com "skype:{query}"',
            f'site:profile.live.com "{query}"',
            f'inurl:skype "{query}"',
            f'"skype username" "{query}"',
            f'"skype:{query}"',
            f'filetype:xml "skype" "{query}"'
        ]
        
        print(f'{COLOR_CODE["GREEN"]}[+] Google dorks для поиска в Skype:{COLOR_CODE["RESET"]}')
        for i, dork in enumerate(dorks, 1):
            print(f'{COLOR_CODE["CYAN"]}{i}.{COLOR_CODE["RESET"]} {dork}')
        
        # Дополнительная информация
        print(f'\n{COLOR_CODE["YELLOW"]}[💡 СОВЕТЫ ДЛЯ ПОИСКА SKYPE]:{COLOR_CODE["RESET"]}')
        tips = [
            "Используйте комбинацию имени и фамилии",
            "Попробуйте различные варианты написания",
            "Ищите в социальных сетях с упоминанием Skype",
            "Проверьте форумы и профессиональные сети",
            "Используйте обратный поиск по email"
        ]
        
        for tip in tips:
            print(f'{COLOR_CODE["CYAN"]}   • {tip}{COLOR_CODE["RESET"]}')

if __name__ == "__main__":
    searcher = SkypeSearcher()
    searcher.search_by_username("test_user")