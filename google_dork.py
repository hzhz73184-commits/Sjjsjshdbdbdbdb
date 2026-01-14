import webbrowser
import urllib.parse

class AdvancedGoogleDorkGenerator:
    def __init__(self):
        self.dork_categories = {
            'поиск_по_сайту': [
                'site:example.com "{query}"',
                'site:gov.* "{query}"',
                'site:edu.* "{query}"',
            ],
            'поиск_файлов': [
                'filetype:pdf "{query}"',
                'filetype:doc "{query}" OR filetype:docx "{query}"',
                'filetype:xls "{query}" OR filetype:xlsx "{query}"',
                'filetype:ppt "{query}" OR filetype:pptx "{query}"',
                'filetype:txt "{query}"',
            ],
            'поиск_в_URL': [
                'inurl:admin "{query}"',
                'inurl:login "{query}"',
                'inurl:password "{query}"',
                'inurl:config "{query}"',
            ],
            'поиск_в_заголовке': [
                'intitle:"index of" "{query}"',
                'intitle:"admin" "{query}"',
                'intitle:"login" "{query}"',
                'intitle:"password" "{query}"',
            ],
            'поиск_в_тексте': [
                'intext:"username" "{query}"',
                'intext:"password" "{query}"',
                'intext:"login" "{query}"',
                'intext:"database" "{query}"',
            ],
            'расширенный_поиск': [
                '"{query}" AND (intext:password OR intext:login)',
                '"{query}" AND (filetype:pdf OR filetype:doc)',
                '"{query}" -site:facebook.com -site:twitter.com',
                '"{query}" after:2023',
                '"{query}" before:2020',
            ]
        }

    def generate_dorks(self, query):
        all_dorks = []
        for category, templates in self.dork_categories.items():
            for template in templates:
                dork = template.format(query=query)
                all_dorks.append(dork)
        return list(set(all_dorks))

    def search_google(self, dork):
        encoded_dork = urllib.parse.quote_plus(dork)
        url = f"https://www.google.com/search?q={encoded_dork}"
        webbrowser.open(url)
        return url

    def display_categories_info(self):
        print("\n=== Категории Google Dorks ===")
        print("1. Поиск по сайту (site:) - поиск на определенных доменах")
        print("2. Поиск файлов (filetype:) - поиск конкретных типов файлов")
        print("3. Поиск в URL (inurl:) - поиск ключевых слов в адресе страницы")
        print("4. Поиск в заголовке (intitle:) - поиск слов в title страницы")
        print("5. Поиск в тексте (intext:) - поиск слов в содержимом страницы")
        print("6. Расширенный поиск - комбинации операторов для точного поиска")
        print("\nПримеры использования:")
        print("site:github.com password")
        print("filetype:pdf confidential")
        print("inurl:admin login")
        print("intitle:\"index of\" /etc/passwd")

if __name__ == "__main__":
    generator = AdvancedGoogleDorkGenerator()
    generator.display_categories_info()
    
    query = input("\nВведите поисковый запрос: ")
    
    if query:
        dorks = generator.generate_dorks(query)
        print(f"\nСгенерировано {len(dorks)} dork-запросов:")
        
        for i, dork in enumerate(dorks, 1):
            print(f"{i}. {dork}")
        
        print("\nОткрываю первый запрос в браузере...")
        generator.search_google(dorks[0])