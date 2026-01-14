import os
import subprocess
import tempfile
import requests
from datetime import datetime

COLOR_CODE = {
    "RESET": "\033[0m", "UNDERLINE": "\033[04m", "GREEN": "\033[32m", 
    "YELLOW": "\033[93m", "RED": "\033[31m", "CYAN": "\033[36m", 
    "BOLD": "\033[01m", "PINK": "\033[95m", "URL_L": "\033[36m", 
    "LI_G": "\033[92m", "F_CL": "\033[0m", "DARK": "\033[90m"
}

class EmailHunter:
    def __init__(self):
        self.check_h8mail_installation()
    
    def check_h8mail_installation(self):
        """Проверяет установлен ли h8mail"""
        try:
            result = subprocess.run(['h8mail', '-h'], capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                self.install_h8mail()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.install_h8mail()
    
    def install_h8mail(self):
        """Устанавливает h8mail если не установлен"""
        print(f'{COLOR_CODE["YELLOW"]}[!] h8mail не найден, пытаюсь установить...{COLOR_CODE["RESET"]}')
        try:
            subprocess.run(['pip3', 'install', 'h8mail'], check=True, capture_output=True)
            print(f'{COLOR_CODE["GREEN"]}[+] h8mail успешно установлен!{COLOR_CODE["RESET"]}')
        except subprocess.CalledProcessError:
            print(f'{COLOR_CODE["RED"]}[!] Не удалось установить h8mail{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["YELLOW"]}[!] Установите вручную: pip3 install h8mail{COLOR_CODE["RESET"]}')
    
    def hunt_emails(self, target):
        """Основная функция поиска email через h8mail"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Начинаю поиск информации для: {target}{COLOR_CODE["RESET"]}')
        
        # Создаем временный файл для цели
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write(target + '\n')
            target_file = f.name
        
        try:
            # Запускаем h8mail
            cmd = ['h8mail', '-t', target, '-c', 'local']
            
            print(f'{COLOR_CODE["CYAN"]}[*] Запуск h8mail...{COLOR_CODE["RESET"]}')
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            
            if result.returncode == 0:
                self.parse_h8mail_output(result.stdout, target)
            else:
                print(f'{COLOR_CODE["RED"]}[!] Ошибка при выполнении h8mail{COLOR_CODE["RESET"]}')
                print(f'{COLOR_CODE["YELLOW"]}[*] Попытка альтернативного метода...{COLOR_CODE["RESET"]}')
                self.alternative_email_search(target)
                
        except subprocess.TimeoutExpired:
            print(f'{COLOR_CODE["RED"]}[!] Таймаут выполнения h8mail{COLOR_CODE["RESET"]}')
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Ошибка: {e}{COLOR_CODE["RESET"]}')
            self.alternative_email_search(target)
        finally:
            # Удаляем временный файл
            if os.path.exists(target_file):
                os.unlink(target_file)
    
    def parse_h8mail_output(self, output, target):
        """Парсит вывод h8mail"""
        print(f'\n{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}[H8MAIL РЕЗУЛЬТАТЫ ДЛЯ: {target}]{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        
        if output:
            lines = output.split('\n')
            found_emails = False
            breach_info = False
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                # Найденные email
                if '@' in line and any(domain in line.lower() for domain in ['.com', '.ru', '.net', '.org']):
                    if not found_emails:
                        print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[📧 НАЙДЕННЫЕ EMAIL АДРЕСА]:{COLOR_CODE["RESET"]}')
                        found_emails = True
                    print(f'{COLOR_CODE["GREEN"]}   📨 {line}{COLOR_CODE["RESET"]}')
                
                # Информация о утечках
                elif any(word in line.lower() for word in ['breach', 'leak', 'password', 'hash']):
                    if not breach_info:
                        print(f'\n{COLOR_CODE["RED"]}{COLOR_CODE["BOLD"]}[🔓 ИНФОРМАЦИЯ О УТЕЧКАХ]:{COLOR_CODE["RESET"]}')
                        breach_info = True
                    print(f'{COLOR_CODE["YELLOW"]}   ⚠  {line}{COLOR_CODE["RESET"]}')
                
                # Другая полезная информация
                elif any(keyword in line.lower() for keyword in ['found', 'result', 'target']):
                    print(f'{COLOR_CODE["CYAN"]}   ℹ  {line}{COLOR_CODE["RESET"]}')
            
            if not found_emails and not breach_info:
                print(f'{COLOR_CODE["YELLOW"]}[!] Прямых результатов не найдено{COLOR_CODE["RESET"]}')
                print(f'{COLOR_CODE["CYAN"]}[*] Полный вывод h8mail:{COLOR_CODE["RESET"]}')
                print(output)
        else:
            print(f'{COLOR_CODE["RED"]}[!] Пустой вывод от h8mail{COLOR_CODE["RESET"]}')
    
    def alternative_email_search(self, target):
        """Альтернативный поиск если h8mail не сработал"""
        print(f'\n{COLOR_CODE["YELLOW"]}{COLOR_CODE["BOLD"]}[АЛЬТЕРНАТИВНЫЙ ПОИСК EMAIL]{COLOR_CODE["RESET"]}')
        
        # Проверяем различные форматы
        if '@' in target:
            # Это email - ищем связанные данные
            username = target.split('@')[0]
            domain = target.split('@')[1]
            
            print(f'{COLOR_CODE["CYAN"]}[*] Анализ email: {target}{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["CYAN"]}[*] Пользователь: {username}{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["CYAN"]}[*] Домен: {domain}{COLOR_CODE["RESET"]}')
            
            # Генерируем возможные варианты
            self.generate_email_variants(username, domain)
            
        else:
            # Это домен или имя пользователя
            print(f'{COLOR_CODE["CYAN"]}[*] Поиск email для: {target}{COLOR_CODE["RESET"]}')
            
            # Генерируем возможные email адреса
            common_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'mail.ru', 'yandex.ru']
            for domain in common_domains:
                print(f'{COLOR_CODE["GREEN"]}   📨 {target}@{domain}{COLOR_CODE["RESET"]}')
    
    def generate_email_variants(self, username, domain):
        """Генерирует варианты email на основе имени пользователя"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Генерация возможных вариантов email:{COLOR_CODE["RESET"]}')
        
        variants = [
            username,
            username + '123',
            username + '2020',
            username + '2021', 
            username + '2022',
            username + '2023',
            username + '1',
            username + '01',
            'admin',
            'administrator',
            'info',
            'contact',
            'support'
        ]
        
        common_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'mail.ru', 'yandex.ru', domain]
        
        for var in variants:
            for dom in common_domains:
                print(f'{COLOR_CODE["GREEN"]}   📨 {var}@{dom}{COLOR_CODE["RESET"]}')

if __name__ == "__main__":
    hunter = EmailHunter()
    hunter.hunt_emails("test@example.com")