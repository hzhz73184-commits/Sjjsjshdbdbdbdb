import asyncio
import requests
from bs4 import BeautifulSoup
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError

COLOR_CODE = {
    "RESET": "\033[0m", "GREEN": "\033[32m", "YELLOW": "\033[93m", 
    "RED": "\033[31m", "CYAN": "\033[36m", "BOLD": "\033[01m", "BLUE": "\033[34m"
}

class VKSearch:
    def __init__(self):
        self.telegram_client = None
        self.is_authenticated = False
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    async def setup_telegram_login(self):
        print(f'\n{COLOR_CODE["CYAN"]}[+] ВХОД В TELEGRAM АККАУНТ{COLOR_CODE["RESET"]}')
        
        api_id = input(f'{COLOR_CODE["YELLOW"]}[?] Введите API ID: {COLOR_CODE["RESET"]}').strip()
        api_hash = input(f'{COLOR_CODE["YELLOW"]}[?] Введите API Hash: {COLOR_CODE["RESET"]}').strip()
        phone = input(f'{COLOR_CODE["YELLOW"]}[?] Введите номер телефона: {COLOR_CODE["RESET"]}').strip()
        
        if not api_id or not api_hash or not phone:
            print(f'{COLOR_CODE["RED"]}[-] Все поля обязательны{COLOR_CODE["RESET"]}')
            return False
        
        try:
            client = TelegramClient(f'session_{phone}', int(api_id), api_hash)
            await client.start(phone=phone)
            
            if await client.is_user_authorized():
                print(f'{COLOR_CODE["GREEN"]}[+] Успешная авторизация в Telegram!{COLOR_CODE["RESET"]}')
                self.telegram_client = client
                self.is_authenticated = True
                return True
            else:
                print(f'{COLOR_CODE["RED"]}[-] Ошибка авторизации{COLOR_CODE["RESET"]}')
                return False
                
        except SessionPasswordNeededError:
            password = input(f'{COLOR_CODE["YELLOW"]}[?] Введите пароль двухфакторной аутентификации: {COLOR_CODE["RESET"]}')
            try:
                await client.sign_in(password=password)
                print(f'{COLOR_CODE["GREEN"]}[+] Успешная авторизация в Telegram!{COLOR_CODE["RESET"]}')
                self.telegram_client = client
                self.is_authenticated = True
                return True
            except Exception as e:
                print(f'{COLOR_CODE["RED"]}[-] Ошибка авторизации: {e}{COLOR_CODE["RESET"]}')
                return False
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[-] Ошибка: {e}{COLOR_CODE["RESET"]}')
            return False

    async def check_vk_history_bot(self, target_id):
        if not self.is_authenticated or not self.telegram_client:
            print(f"{COLOR_CODE['RED']}[-] Сначала выполните вход в Telegram{COLOR_CODE['RESET']}")
            return False

        print(f"{COLOR_CODE['CYAN']}[+] Проверка ID {target_id} через @VKHistoryRobot{COLOR_CODE['RESET']}")

        try:
            bot = await self.telegram_client.get_entity('@VKHistoryRobot')
            
            await self.telegram_client.send_message(bot, f"{target_id}")
            print(f"{COLOR_CODE['GREEN']}[+] Запрос отправлен боту @VKHistoryRobot{COLOR_CODE['RESET']}")
            
            print(f"{COLOR_CODE['YELLOW']}[!] Ожидаем ответ от бота...{COLOR_CODE['RESET']}")
            
            all_responses = []
            response_received = False
            
            for i in range(20):
                async for message in self.telegram_client.iter_messages(bot, limit=20):
                    if message.out == False and message.text and message.id not in [m.id for m in all_responses]:
                        print(f"{COLOR_CODE['GREEN']}[+] Получен ответ от бота:{COLOR_CODE['RESET']}")
                        print(f"{COLOR_CODE['GREEN']}{message.text}{COLOR_CODE['RESET']}")
                        print(f"{COLOR_CODE['CYAN']}{'-'*50}{COLOR_CODE['RESET']}")
                        all_responses.append(message)
                        response_received = True
                
                if response_received and i > 5:
                    break
                    
                await asyncio.sleep(2)
            
            if not response_received:
                print(f"{COLOR_CODE['RED']}[-] Ответ от бота не получен{COLOR_CODE['RESET']}")
            else:
                print(f"{COLOR_CODE['GREEN']}[+] Все ответы от бота получены{COLOR_CODE['RESET']}")
            
            return response_received
            
        except Exception as e:
            print(f"{COLOR_CODE['RED']}[-] Ошибка при работе с ботом: {e}{COLOR_CODE['RESET']}")
            return False

    def search_vk_by_id(self, user_id):
        user_id = str(user_id).replace('id', '').strip()
        
        print(f'{COLOR_CODE["CYAN"]}[+] Поиск ВК по ID: {user_id}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}{"-" * 50}{COLOR_CODE["RESET"]}')
        
        services = [
            {'name': 'VK.Watch', 'url': f'https://vk.watch/{user_id}/profile'},
            {'name': 'VK-SPY', 'url': f'https://vk-spy.ru/{user_id}'},
            {'name': 'Looka.one', 'url': f'https://looka.one/vk_user/id{user_id}'},
            {'name': 'Poiski.pro', 'url': f'https://poiski.pro/vk/user/id{user_id}'},
            {'name': '220VK', 'url': f'http://220vk.com/profile/{user_id}'},
            {'name': 'Online-VK', 'url': f'https://online-vk.ru/pivatfriends.php?id={user_id}'},
            {'name': 'InInterests', 'url': f'http://ininterests.com/profile/{user_id}'},
            {'name': 'RegVK', 'url': f'https://regvk.com/id/{user_id}'},
            {'name': 'VK App', 'url': f'https://vk.com/app7183114_{user_id}'},
            {'name': 'VKAnketa', 'url': f'https://vkanketa.ru/info-vkontakte.php?user={user_id}'},
        ]
        
        found_services = []
        
        for service in services:
            try:
                response = self.session.get(service['url'], timeout=5)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    title = soup.find('title')
                    title_text = title.get_text().strip() if title else ""
                    
                    error_indicators = ['404', 'not found', 'error', 'ошибка', 'не найден']
                    if not any(indicator in title_text.lower() for indicator in error_indicators):
                        print(f'{COLOR_CODE["GREEN"]}[+] {service["name"]}: НАЙДЕНО {COLOR_CODE["BLUE"]}{service["url"]}{COLOR_CODE["RESET"]}')
                        if title_text and len(title_text) < 100:
                            print(f'{COLOR_CODE["GREEN"]}   {title_text}{COLOR_CODE["RESET"]}')
                        found_services.append(service['url'])
                    else:
                        continue
                else:
                    continue
            except:
                continue

        if found_services:
            print(f'\n{COLOR_CODE["GREEN"]}[+] Найдена информация на сайтах:{COLOR_CODE["RESET"]}')
            for url in found_services:
                print(f'{COLOR_CODE["GREEN"]}   {url}{COLOR_CODE["RESET"]}')

        print(f'\n{COLOR_CODE["YELLOW"]}[+] Все ссылки для проверки:{COLOR_CODE["RESET"]}')
        all_links = [
            f'https://vk.watch/{user_id}/profile',
            f'https://vk-spy.ru/{user_id}',
            f'https://looka.one/vk_user/id{user_id}',
            f'https://poiski.pro/vk/user/id{user_id}',
            f'http://220vk.com/profile/{user_id}',
            f'https://online-vk.ru/pivatfriends.php?id={user_id}',
            f'http://ininterests.com/profile/{user_id}',
            f'https://regvk.com/id/{user_id}',
            f'https://vk.com/app7183114_{user_id}',
            f'https://vkanketa.ru/info-vkontakte.php?user={user_id}',
            f'https://vk.com/id{user_id}',
            f'https://vk.com/photo{user_id}',
            f'https://vk.com/friends{user_id}',
            f'https://vk.com/video{user_id}',
            f'https://vk.com/audio{user_id}',
            f'https://vk.com/albums{user_id}',
            f'https://vk.com/feed?obj={user_id}',
            f'https://vk.com/wall{user_id}',
            f'https://vk.com/gifts{user_id}',
        ]
        
        for link in all_links:
            if link in found_services:
                print(f'{COLOR_CODE["GREEN"]}   {link}{COLOR_CODE["RESET"]}')
            else:
                print(f'{COLOR_CODE["BLUE"]}   {link}{COLOR_CODE["RESET"]}')
        
        return len(found_services) > 0

async def main_menu():
    vk = VKSearch()
    
    while True:
        print(f'\n{COLOR_CODE["CYAN"]}{"="*50}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["BOLD"]}    VK SEARCH TOOL{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}{"="*50}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}1. Войти в Telegram аккаунт{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}2. Проверить через @VKHistoryRobot{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}3. Поиск по ID через ссылки{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["RED"]}0. Выход{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}{"-"*50}{COLOR_CODE["RESET"]}')
        
        choice = input(f'{COLOR_CODE["YELLOW"]}[?] Выберите вариант: {COLOR_CODE["RESET"]}').strip()
        
        if choice == '1':
            success = await vk.setup_telegram_login()
            if success:
                print(f'{COLOR_CODE["GREEN"]}[+] Telegram аккаунт подключен!{COLOR_CODE["RESET"]}')
            else:
                print(f'{COLOR_CODE["RED"]}[-] Не удалось подключить Telegram аккаунт{COLOR_CODE["RESET"]}')
        
        elif choice == '2':
            if vk.is_authenticated:
                target_id = input(f'{COLOR_CODE["YELLOW"]}[?] Введите ID для проверки: {COLOR_CODE["RESET"]}').strip()
                if target_id:
                    await vk.check_vk_history_bot(target_id)
            else:
                print(f'{COLOR_CODE["RED"]}[-] Сначала выполните вход в Telegram{COLOR_CODE["RESET"]}')
        
        elif choice == '3':
            user_id = input(f'{COLOR_CODE["YELLOW"]}[?] Введите ID для поиска: {COLOR_CODE["RESET"]}').strip()
            if user_id:
                vk.search_vk_by_id(user_id)
        
        elif choice == '0':
            if vk.telegram_client:
                await vk.telegram_client.disconnect()
            print(f'{COLOR_CODE["GREEN"]}[+] Выход...{COLOR_CODE["RESET"]}')
            break
        
        else:
            print(f'{COLOR_CODE["RED"]}[-] Неверный выбор{COLOR_CODE["RESET"]}')
        
        input(f'\n{COLOR_CODE["YELLOW"]}[!] Нажмите Enter для продолжения...{COLOR_CODE["RESET"]}')

if __name__ == "__main__":
    asyncio.run(main_menu())