import urllib.parse

COLOR_CODE = {
    "RESET": "\033[0m", "UNDERLINE": "\033[04m", "GREEN": "\033[32m", 
    "YELLOW": "\033[93m", "RED": "\033[31m", "CYAN": "\033[36m", 
    "BOLD": "\033[01m", "PINK": "\033[95m", "URL_L": "\033[36m", 
    "LI_G": "\033[92m", "F_CL": "\033[0m", "DARK": "\033[90m",
    "BLUE": "\033[34m"
}

class VKPersonalSearch:
    def __init__(self):
        pass

    def search_vk_by_personal_data(self, last_name, first_name, middle_name=None, city=None):
        """Поиск ВКонтакте по ФИО и городу через Google dorking"""
        print(f'{COLOR_CODE["CYAN"]}[+] VK Search by personal data:{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}[+] Name: {last_name} {first_name} {middle_name if middle_name else ""}{COLOR_CODE["RESET"]}')
        if city:
            print(f'{COLOR_CODE["CYAN"]}[+] City: {city}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}{"-" * 50}{COLOR_CODE["RESET"]}')
        
        dorks = self._generate_personal_dorks(last_name, first_name, middle_name, city)
        
        print(f'{COLOR_CODE["GREEN"]}[+] Generated Google dorks:{COLOR_CODE["RESET"]}\n')
        for i, dork in enumerate(dorks, 1):
            google_url = f"https://www.google.com/search?q={urllib.parse.quote(dork)}"
            print(f'{COLOR_CODE["BLUE"]}{i}.{COLOR_CODE["RESET"]} {dork}')
            print(f'{COLOR_CODE["DARK"]}   🔗 {google_url}{COLOR_CODE["RESET"]}\n')
        
        print(f'{COLOR_CODE["YELLOW"]}[!] Copy these links and check in browser{COLOR_CODE["RESET"]}')
        return len(dorks)

    def _generate_personal_dorks(self, last_name, first_name, middle_name, city):
        """Генерация Google dorks на основе персональных данных"""
        dorks = []
        
        # Полное ФИО
        if last_name and first_name and middle_name:
            full_name = f"{last_name} {first_name} {middle_name}"
            dorks.append(f'"{full_name}" site:vk.com')
            dorks.append(f'"{full_name}" "вконтакте"')
            if city:
                dorks.append(f'"{full_name}" "{city}" site:vk.com')
                dorks.append(f'"{full_name}" "{city}" "вконтакте"')
        
        # Фамилия + Имя
        if last_name and first_name:
            name = f"{last_name} {first_name}"
            dorks.append(f'"{name}" site:vk.com')
            dorks.append(f'"{name}" "вконтакте"')
            dorks.append(f'inurl:vk.com "{name}"')
            
            if city:
                dorks.append(f'"{name}" "{city}" site:vk.com')
                dorks.append(f'"{name}" "{city}" "вконтакте"')
                dorks.append(f'"{name}" + {city} + "вконтакте"')
                dorks.append(f'inurl:vk.com "{name}" "{city}"')
        
        # Дополнительные варианты
        if last_name and first_name:
            # Вариант с инициалами
            if middle_name:
                initials = f"{last_name} {first_name[0]}.{middle_name[0]}."
                dorks.append(f'"{initials}" site:vk.com')
                if city:
                    dorks.append(f'"{initials}" "{city}" site:vk.com')
            
            # Обратный порядок
            dorks.append(f'"{first_name} {last_name}" site:vk.com')
            if city:
                dorks.append(f'"{first_name} {last_name}" "{city}" site:vk.com')
            
            # Разные комбинации
            dorks.append(f'site:vk.com "{last_name}" "{first_name}"')
            if city:
                dorks.append(f'site:vk.com "{last_name}" "{first_name}" "{city}"')
        
        return dorks