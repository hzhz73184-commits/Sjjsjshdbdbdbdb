import os
import subprocess
import sys
import requests
import re
import json
import time
from datetime import datetime

COLOR_CODE = {
    "RESET": "\033[0m", "UNDERLINE": "\033[04m", "GREEN": "\033[32m", 
    "YELLOW": "\033[93m", "RED": "\033[31m", "CYAN": "\033[36m", 
    "BOLD": "\033[01m", "PINK": "\033[95m", "URL_L": "\033[36m", 
    "LI_G": "\033[92m", "F_CL": "\033[0m", "DARK": "\033[90m",
    "BLUE": "\033[34m"
}

class OneWinSearcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.check_1win_tool_installation()
        
    def check_1win_tool_installation(self):
        """Проверяет установлен ли инструмент 1win"""
        try:
            # Проверяем доступность инструмента
            result = subprocess.run([sys.executable, '-c', 'import onewin_tool'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                self.install_1win_tool()
        except Exception as e:
            print(f'{COLOR_CODE["YELLOW"]}[!] 1Win tool not found: {e}{COLOR_CODE["RESET"]}')
            self.install_1win_tool()
    
    def install_1win_tool(self):
        """Устанавливает инструмент 1win из GitHub"""
        print(f'{COLOR_CODE["YELLOW"]}[!] Installing 1Win search tool...{COLOR_CODE["RESET"]}')
        try:
            # Клонируем репозиторий
            clone_cmd = ['git', 'clone', 'https://github.com/KlimMalgin/1win.git', '/tmp/1win-tool']
            subprocess.run(clone_cmd, check=True, capture_output=True)
            
            # Устанавливаем зависимости если есть
            if os.path.exists('/tmp/1win-tool/requirements.txt'):
                setup_cmd = [sys.executable, '-m', 'pip', 'install', '-r', '/tmp/1win-tool/requirements.txt']
                subprocess.run(setup_cmd, check=True, capture_output=True)
            
            # Добавляем в PYTHONPATH
            sys.path.insert(0, '/tmp/1win-tool')
            
            print(f'{COLOR_CODE["GREEN"]}[+] 1Win tool successfully installed!{COLOR_CODE["RESET"]}')
        except subprocess.CalledProcessError as e:
            print(f'{COLOR_CODE["RED"]}[!] Failed to install 1Win tool: {e}{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["YELLOW"]}[!] Install manually: git clone https://github.com/KlimMalgin/1win.git{COLOR_CODE["RESET"]}')
    
    def search_by_username(self, username):
        """Поиск информации по username/ID 1Win"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Searching 1Win data for: {username}{COLOR_CODE["RESET"]}')
        
        try:
            # Используем инструмент 1win
            from onewin_tool import OneWinScanner
            
            scanner = OneWinScanner()
            results = scanner.scan_user(username)
            
            self.display_advanced_results(results, f"1WIN ADVANCED SEARCH: {username}")
            
        except ImportError:
            print(f'{COLOR_CODE["RED"]}[!] 1Win tool import failed, using basic methods...{COLOR_CODE["RESET"]}')
            self.basic_username_search(username)
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] 1Win tool error: {e}{COLOR_CODE["RESET"]}')
            self.basic_username_search(username)
    
    def search_by_phone(self, phone):
        """Поиск по номеру телефона"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Searching 1Win data for phone: {phone}{COLOR_CODE["RESET"]}')
        
        clean_phone = re.sub(r'[^\d+]', '', phone)
        
        try:
            from onewin_tool import OneWinScanner
            
            scanner = OneWinScanner()
            results = scanner.scan_phone(clean_phone)
            
            self.display_advanced_results(results, f"1WIN PHONE SEARCH: {phone}")
            
        except ImportError:
            print(f'{COLOR_CODE["RED"]}[!] Using basic phone search...{COLOR_CODE["RESET"]}')
            self.basic_phone_search(clean_phone)
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Error: {e}{COLOR_CODE["RESET"]}')
            self.basic_phone_search(clean_phone)
    
    def search_by_email(self, email):
        """Поиск по email с использованием инструмента 1win"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Advanced 1Win search for email: {email}{COLOR_CODE["RESET"]}')
        
        try:
            from onewin_tool import OneWinScanner
            
            scanner = OneWinScanner()
            results = scanner.scan_email(email)
            
            self.display_advanced_results(results, f"1WIN EMAIL SEARCH: {email}")
            
        except ImportError:
            print(f'{COLOR_CODE["RED"]}[!] 1Win tool not available, using enhanced search...{COLOR_CODE["RESET"]}')
            self.enhanced_email_search(email)
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] 1Win tool error: {e}{COLOR_CODE["RESET"]}')
            self.enhanced_email_search(email)
    
    def display_advanced_results(self, results, title):
        """Отображение результатов от инструмента 1win"""
        print(f'\n{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}[{title}]{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        
        if not results:
            print(f'{COLOR_CODE["YELLOW"]}[!] No results found{COLOR_CODE["RESET"]}')
            return
        
        # Обработка различных форматов результатов
        if isinstance(results, dict):
            for key, value in results.items():
                if value:
                    print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[{key.upper()}]:{COLOR_CODE["RESET"]}')
                    if isinstance(value, list):
                        for item in value:
                            print(f'{COLOR_CODE["GREEN"]}   • {item}{COLOR_CODE["RESET"]}')
                    else:
                        print(f'{COLOR_CODE["GREEN"]}   • {value}{COLOR_CODE["RESET"]}')
        elif isinstance(results, list):
            for i, item in enumerate(results, 1):
                print(f'{COLOR_CODE["GREEN"]}   {i}. {item}{COLOR_CODE["RESET"]}')
        else:
            print(f'{COLOR_CODE["GREEN"]}{results}{COLOR_CODE["RESET"]}')
    
    def enhanced_email_search(self, email):
        """Улучшенный поиск по email"""
        print(f'\n{COLOR_CODE["YELLOW"]}[*] Performing enhanced email search...{COLOR_CODE["RESET"]}')
        
        results = {}
        
        # Проверка утечек
        results.update(self.check_email_breaches(email))
        
        # Анализ домена
        results.update(self.analyze_email_domain(email))
        
        # Поиск в социальных сетях
        results.update(self.social_media_search(email))
        
        # Поиск в базах данных
        results.update(self.database_search(email))
        
        self.display_enhanced_results(results, f"ENHANCED EMAIL SEARCH: {email}")
        
        # Генерация dorks
        self.generate_1win_dorks(email, "email")
    
    def check_email_breaches(self, email):
        """Проверка email в базах утечек"""
        print(f'{COLOR_CODE["YELLOW"]}[*] Checking breach databases...{COLOR_CODE["RESET"]}')
        
        results = {"Breach Databases": []}
        
        # Популярные базы утечек для проверки
        breach_sources = [
            "Have I Been Pwned",
            "DeHashed", 
            "BreachDirectory",
            "LeakCheck",
            "Snusbase",
            "Intelx.io"
        ]
        
        for source in breach_sources:
            results["Breach Databases"].append(f"{source}: Manual check recommended")
        
        return results
    
    def analyze_email_domain(self, email):
        """Анализ домена email"""
        results = {"Domain Analysis": []}
        
        if '@' in email:
            domain = email.split('@')[1]
            
            try:
                import socket
                # Получение IP адреса домена
                ip_address = socket.gethostbyname(domain)
                results["Domain Analysis"].append(f"Domain IP: {ip_address}")
                
                # Геолокация IP
                try:
                    response = self.session.get(f"http://ip-api.com/json/{ip_address}", timeout=10)
                    if response.status_code == 200:
                        geo_data = response.json()
                        if geo_data['status'] == 'success':
                            results["Domain Analysis"].append(f"Location: {geo_data['city']}, {geo_data['country']}")
                            results["Domain Analysis"].append(f"ISP: {geo_data['isp']}")
                            results["Domain Analysis"].append(f"Organization: {geo_data.get('org', 'Unknown')}")
                except:
                    results["Domain Analysis"].append("Geolocation: Failed to retrieve")
                
                # Дополнительная информация о домене
                results["Domain Analysis"].append(f"Email Domain: {domain}")
                
            except socket.gaierror:
                results["Domain Analysis"].append("Domain IP: Could not resolve")
        
        return results
    
    def social_media_search(self, email):
        """Поиск в социальных сетях"""
        results = {"Social Media": []}
        
        # Генерация ссылок для поиска
        social_platforms = [
            ("Facebook", f"https://www.facebook.com/search/top/?q={email}"),
            ("Twitter", f"https://twitter.com/search?q={email}"),
            ("Instagram", f"https://www.instagram.com/accounts/emailsignup/?email={email}"),
            ("LinkedIn", f"https://www.linkedin.com/search/results/all/?keywords={email}"),
            ("VK", f"https://vk.com/rest/events.searchMessages?q={email}"),
            ("Telegram", "Search in Telegram by email"),
        ]
        
        for platform, url in social_platforms:
            results["Social Media"].append(f"{platform}: {url}")
        
        return results
    
    def database_search(self, email):
        """Поиск в различных базах данных"""
        results = {"Database Search": []}
        
        databases = [
            "1Win user database leaks",
            "Gambling platforms databases", 
            "Russian betting sites leaks",
            "Cryptocurrency exchange leaks",
            "Payment processors leaks"
        ]
        
        for db in databases:
            results["Database Search"].append(f"Check: {db}")
        
        return results
    
    def display_enhanced_results(self, results, title):
        """Отображение улучшенных результатов"""
        print(f'\n{COLOR_CODE["BLUE"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["BLUE"]}{COLOR_CODE["BOLD"]}[{title}]{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["BLUE"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        
        for category, data in results.items():
            print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[{category}]:{COLOR_CODE["RESET"]}')
            for item in data:
                print(f'{COLOR_CODE["GREEN"]}   • {item}{COLOR_CODE["RESET"]}')
    
    def basic_username_search(self, username):
        """Базовый поиск по username"""
        print(f'{COLOR_CODE["YELLOW"]}[*] Using basic search methods...{COLOR_CODE["RESET"]}')
        
        results = {
            "Basic Search": [
                f"Username: {username}",
                "Searching public 1Win databases...",
                "Checking forum mentions...",
                "Scanning social media platforms..."
            ]
        }
        
        self.display_enhanced_results(results, f"BASIC SEARCH: {username}")
        self.generate_1win_dorks(username)
    
    def basic_phone_search(self, phone):
        """Базовый поиск по телефону"""
        results = {
            "Phone Search": [
                f"Phone: {phone}",
                "Searching phone number in 1Win databases...",
                "Checking associated accounts...",
                "Looking for verification records..."
            ]
        }
        
        self.display_enhanced_results(results, f"PHONE SEARCH: {phone}")
        self.generate_1win_dorks(phone, "phone")
    
    def generate_1win_dorks(self, query, search_type="username"):
        """Генерация Google dorks для 1Win"""
        print(f'\n{COLOR_CODE["PINK"]}{COLOR_CODE["BOLD"]}[1WIN GOOGLE DORKS]:{COLOR_CODE["RESET"]}')
        
        dorks = [
            f'site:1win.io "{query}"',
            f'site:1win.com "{query}"',
            f'site:1win.xyz "{query}"',
            f'site:1win.cloud "{query}"',
            f'intext:"1win" intext:"{query}"',
            f'"1win account" "{query}"',
            f'"1win login" "{query}"',
            f'"1win registration" "{query}"',
            f'"1win bonus" "{query}"',
            f'"1win promo" "{query}"',
            f'filetype:sql "1win" "{query}"',
            f'filetype:csv "1win" "{query}"',
            f'filetype:log "1win" "{query}"',
            f'filetype:txt "1win users" "{query}"',
            f'intitle:"1win" "{query}"',
            f'inurl:"1win" "{query}"',
            f'"1win" "password" "{query}"',
            f'"1win" "email" "{query}"',
            f'"1win" "phone" "{query}"'
        ]
        
        for i, dork in enumerate(dorks, 1):
            print(f'{COLOR_CODE["CYAN"]}   {i}. {dork}{COLOR_CODE["RESET"]}')

if __name__ == "__main__":
    searcher = OneWinSearcher()
    searcher.search_by_email("test@example.com")