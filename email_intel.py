#!/usr/bin/env python3
import requests
import re
import json
import subprocess
import sys
import os
from datetime import datetime

COLOR_CODE = {
    "RESET": "\033[0m", "GREEN": "\033[32m", "RED": "\033[31m", 
    "CYAN": "\033[36m", "BOLD": "\033[01m", "YELLOW": "\033[93m",
    "BLUE": "\033[34m", "PINK": "\033[95m"
}

class EmailIntelligence:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def comprehensive_email_search(self, email):
        """Комплексный поиск по email"""
        print(f'{COLOR_CODE["CYAN"]}[*] Starting comprehensive search for: {email}{COLOR_CODE["RESET"]}')
        
        results = {}
        
        # 1. Blackbird поиск
        print(f'{COLOR_CODE["YELLOW"]}[1] Searching with Blackbird...{COLOR_CODE["RESET"]}')
        results['blackbird'] = self.blackbird_search(email)
        
        # 2. Holehe поиск
        print(f'{COLOR_CODE["YELLOW"]}[2] Searching with Holehe...{COLOR_CODE["RESET"]}')
        results['holehe'] = self.holehe_search(email)
        
        # 3. H8mail поиск
        print(f'{COLOR_CODE["YELLOW"]}[3] Searching with H8mail...{COLOR_CODE["RESET"]}')
        results['h8mail'] = self.h8mail_search(email)
        
        # 4. Публичные API проверки
        print(f'{COLOR_CODE["YELLOW"]}[4] Checking public APIs...{COLOR_CODE["RESET"]}')
        results['public_apis'] = self.public_api_checks(email)
        
        # 5. Социальные сети
        print(f'{COLOR_CODE["YELLOW"]}[5] Checking social media...{COLOR_CODE["RESET"]}')
        results['social_media'] = self.social_media_search(email)
        
        # 6. Дополнительные проверки
        print(f'{COLOR_CODE["YELLOW"]}[6] Additional checks...{COLOR_CODE["RESET"]}')
        results['additional'] = self.additional_checks(email)
        
        return results
    
    def blackbird_search(self, email):
        """Поиск через Blackbird"""
        results = {"status": "Not installed", "data": []}
        
        try:
            # Проверяем установлен ли Blackbird
            result = subprocess.run(['blackbird', '-h'], capture_output=True, text=True)
            
            if result.returncode == 0:
                # Blackbird установлен - запускаем поиск
                cmd = ['blackbird', '-e', email, '-n', '10']
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                
                if result.returncode == 0:
                    results["status"] = "Success"
                    # Парсим вывод Blackbird
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if email in line or 'found' in line.lower():
                            results["data"].append(line.strip())
                else:
                    results["status"] = f"Error: {result.stderr}"
            else:
                results["status"] = "Not installed"
                results["data"] = ["Install: pip install blackbird-osint"]
                
        except FileNotFoundError:
            results["status"] = "Not installed"
            results["data"] = [
                "Blackbird not found",
                "Install: pip install blackbird-osint",
                "Or use: git clone https://github.com/p1ngul1n0/blackbird"
            ]
        except subprocess.TimeoutExpired:
            results["status"] = "Timeout"
            results["data"] = ["Search took too long"]
        except Exception as e:
            results["status"] = f"Error: {str(e)}"
            
        return results
    
    def holehe_search(self, email):
        """Поиск через Holehe"""
        results = {"status": "Not installed", "data": []}
        
        try:
            # Проверяем установлен ли Holehe
            result = subprocess.run([sys.executable, '-m', 'holehe', '--version'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                # Holehe установлен
                cmd = [sys.executable, '-m', 'holehe', email, '--no-color']
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                
                if result.returncode == 0:
                    results["status"] = "Success"
                    lines = result.stdout.split('\n')
                    
                    for line in lines:
                        line = line.strip()
                        if any(x in line for x in ['[+]', '[-]', '[x]']):
                            results["data"].append(line)
                            
                    if not results["data"]:
                        results["data"] = ["No results found"]
                else:
                    results["status"] = f"Error: {result.stderr}"
            else:
                results["status"] = "Not installed"
                results["data"] = ["Install: pip install holehe"]
                
        except subprocess.TimeoutExpired:
            results["status"] = "Timeout"
        except Exception as e:
            results["status"] = f"Error: {str(e)}"
            
        return results
    
    def h8mail_search(self, email):
        """Поиск через H8mail"""
        results = {"status": "Not installed", "data": []}
        
        try:
            # Проверяем установлен ли H8mail
            result = subprocess.run(['h8mail', '-h'], capture_output=True, text=True)
            
            if result.returncode == 0:
                # H8mail установлен
                cmd = ['h8mail', '-t', email, '-c', 'local']
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                
                if result.returncode == 0:
                    results["status"] = "Success"
                    lines = result.stdout.split('\n')
                    
                    for line in lines:
                        if any(x in line.lower() for x in ['breach', 'leak', 'found', email]):
                            results["data"].append(line.strip())
                            
                    if not results["data"]:
                        results["data"] = ["No breach data found"]
                else:
                    results["status"] = f"Error: {result.stderr}"
            else:
                results["status"] = "Not installed"
                results["data"] = ["Install: pip install h8mail"]
                
        except FileNotFoundError:
            results["status"] = "Not installed"
            results["data"] = ["Install: pip install h8mail"]
        except subprocess.TimeoutExpired:
            results["status"] = "Timeout"
        except Exception as e:
            results["status"] = f"Error: {str(e)}"
            
        return results
    
    def public_api_checks(self, email):
        """Проверки через публичные API"""
        results = {"status": "Completed", "data": []}
        
        # 1. Проверка формата email
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            results["data"].append("❌ Invalid email format")
        else:
            results["data"].append("✅ Valid email format")
        
        # 2. Анализ домена
        domain = email.split('@')[1] if '@' in email else ""
        if domain:
            results["data"].append(f"🌐 Domain: {domain}")
            
            # Популярные домены
            popular_domains = {
                'gmail.com': 'Google',
                'yahoo.com': 'Yahoo', 
                'outlook.com': 'Microsoft',
                'hotmail.com': 'Microsoft',
                'mail.ru': 'Mail.ru',
                'yandex.ru': 'Yandex',
                'rambler.ru': 'Rambler'
            }
            
            if domain in popular_domains:
                results["data"].append(f"📧 Provider: {popular_domains[domain]}")
        
        # 3. Gravatar проверка
        try:
            import hashlib
            email_hash = hashlib.md5(email.lower().encode()).hexdigest()
            gravatar_url = f"https://www.gravatar.com/avatar/{email_hash}?d=404"
            
            response = self.session.head(gravatar_url, timeout=5)
            if response.status_code == 200:
                results["data"].append("🖼️  Gravatar profile exists")
            else:
                results["data"].append("❌ No Gravatar profile")
        except:
            results["data"].append("⚡ Gravatar check failed")
        
        # 4. Have I Been Pwned (базовый чек)
        results["data"].append("🔓 Check breaches: https://haveibeenpwned.com/")
        
        return results
    
    def social_media_search(self, email):
        """Поиск в социальных сетях"""
        results = {"status": "Completed", "data": []}
        
        social_platforms = [
            ("Facebook", f"https://www.facebook.com/search/top/?q={email}"),
            ("Twitter", f"https://twitter.com/search?q={email}"),
            ("Instagram", f"https://www.instagram.com/accounts/emailsignup/?email={email}"),
            ("LinkedIn", f"https://www.linkedin.com/search/results/all/?keywords={email}"),
            ("VK", f"https://vk.com/rest/events.searchMessages?q={email}"),
            ("Telegram", "Search by email in Telegram"),
        ]
        
        for platform, url in social_platforms:
            results["data"].append(f"🔍 {platform}: {url}")
        
        return results
    
    def additional_checks(self, email):
        """Дополнительные проверки"""
        results = {"status": "Completed", "data": []}
        
        # Генерация Google dorks
        dorks = [
            f'site:pastebin.com "{email}"',
            f'intext:"{email}" filetype:log',
            f'intext:"{email}" filetype:sql',
            f'intext:"{email}" filetype:csv',
            f'intext:"{email}" "password"',
            f'"{email}" "leak" "breach"'
        ]
        
        results["data"].append("🔎 Google Dorks:")
        for dork in dorks[:3]:  # Показываем первые 3
            results["data"].append(f"   {dork}")
        
        # Рекомендации
        results["data"].append("💡 Recommendations:")
        results["data"].append("   • Check data breaches manually")
        results["data"].append("   • Use multiple OSINT tools")
        results["data"].append("   • Verify information from multiple sources")
        
        return results
    
    def display_results(self, email, results):
        """Отображение результатов"""
        print(f'\n{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}[COMPREHENSIVE EMAIL SEARCH: {email}]{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        
        tools_order = ['blackbird', 'holehe', 'h8mail', 'public_apis', 'social_media', 'additional']
        tool_names = {
            'blackbird': '🦅 Blackbird Search',
            'holehe': '🕳️ Holehe Breach Check', 
            'h8mail': '📧 H8mail Breach Check',
            'public_apis': '🌐 Public API Checks',
            'social_media': '📱 Social Media Search',
            'additional': '🔍 Additional Intelligence'
        }
        
        for tool in tools_order:
            if tool in results:
                data = results[tool]
                print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[{tool_names[tool]}]:{COLOR_CODE["RESET"]}')
                print(f'{COLOR_CODE["YELLOW"]}Status: {data["status"]}{COLOR_CODE["RESET"]}')
                
                for item in data["data"]:
                    if any(x in item for x in ['❌', 'Error:', 'failed', 'Not installed']):
                        print(f'{COLOR_CODE["RED"]}   {item}{COLOR_CODE["RESET"]}')
                    elif any(x in item for x in ['✅', 'Success', 'exists', 'Valid']):
                        print(f'{COLOR_CODE["GREEN"]}   {item}{COLOR_CODE["RESET"]}')
                    elif any(x in item for x in ['🔍', '🌐', '📧', '🖼️', '🔓']):
                        print(f'{COLOR_CODE["BLUE"]}   {item}{COLOR_CODE["RESET"]}')
                    else:
                        print(f'{COLOR_CODE["RESET"]}   {item}')

def install_dependencies():
    """Установка необходимых зависимостей"""
    print(f'{COLOR_CODE["YELLOW"]}[*] Checking dependencies...{COLOR_CODE["RESET"]}')
    
    tools = [
        ('blackbird-osint', 'blackbird'),
        ('holehe', 'holehe'),
        ('h8mail', 'h8mail')
    ]
    
    for package, command in tools:
        try:
            subprocess.run([command, '-h'], capture_output=True, check=True)
            print(f'{COLOR_CODE["GREEN"]}✅ {package} is installed{COLOR_CODE["RESET"]}')
        except:
            print(f'{COLOR_CODE["RED"]}❌ {package} not installed{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["CYAN"]}   Install: pip install {package}{COLOR_CODE["RESET"]}')

def main():
    """Главная функция"""
    print(f'{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}')
    print("📧 Comprehensive Email Intelligence Tool")
    print(f'{COLOR_CODE["RESET"]}')
    
    # Проверка зависимостей
    install_dependencies()
    
    email_intel = EmailIntelligence()
    
    while True:
        print(f'\n{COLOR_CODE["CYAN"]}Options:{COLOR_CODE["RESET"]}')
        print("1. 🔍 Comprehensive email search")
        print("2. 📋 Check dependencies") 
        print("3. 🚪 Exit")
        
        choice = input(f'\n{COLOR_CODE["CYAN"]}Select: {COLOR_CODE["RESET"]}').strip()
        
        if choice == '1':
            email = input(f'{COLOR_CODE["CYAN"]}Enter email: {COLOR_CODE["RESET"]}').strip()
            
            if email and '@' in email:
                results = email_intel.comprehensive_email_search(email)
                email_intel.display_results(email, results)
            else:
                print(f'{COLOR_CODE["RED"]}Invalid email format{COLOR_CODE["RESET"]}')
                
        elif choice == '2':
            install_dependencies()
            
        elif choice == '3':
            print(f'{COLOR_CODE["GREEN"]}Goodbye!{COLOR_CODE["RESET"]}')
            break
            
        else:
            print(f'{COLOR_CODE["RED"]}Invalid selection{COLOR_CODE["RESET"]}')

if __name__ == "__main__":
    main()