import requests
import json
import re
from bs4 import BeautifulSoup

class EmailBreacher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def check_scylla(self, email):
        """Проверка через базу Scylla"""
        try:
            url = f"https://scylla.so/search?q={email}&size=100"
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None
    
    def check_intelx(self, email):
        """Проверка через Intelligence X"""
        try:
            url = "https://2.intelx.io/phonebook/search"
            payload = {"term": email, "maxresults": 100, "media": 0, "target": 0}
            response = self.session.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None
    
    def check_leaklooker(self, email):
        """Проверка через LeakLooker"""
        try:
            url = f"https://leaklooker.de/api/search?query=email:{email}"
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None
    
    def check_dehashed(self, email):
        """Проверка через Dehashed"""
        try:
            url = f"https://www.dehashed.com/search?query={email}"
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                if "No results found" not in response.text:
                    return "Найдены данные в Dehashed"
            return None
        except:
            return None
    
    def check_social_media(self, email):
        """Проверка наличия email в социальных сетях"""
        platforms = {
            'facebook': f'https://www.facebook.com/{email}',
            'twitter': f'https://twitter.com/{email}',
            'instagram': f'https://www.instagram.com/{email}/',
            'vk': f'https://vk.com/{email}'
        }
        
        results = {}
        for platform, url in platforms.items():
            try:
                response = self.session.get(url, timeout=5, allow_redirects=False)
                if response.status_code in [200, 301, 302]:
                    results[platform] = 'Возможно существует'
            except:
                pass
        
        return results
    
    def check_gravatar(self, email):
        """Проверка Gravatar профиля"""
        import hashlib
        email_hash = hashlib.md5(email.lower().encode()).hexdigest()
        gravatar_url = f"https://www.gravatar.com/{email_hash}"
        
        try:
            response = self.session.get(gravatar_url, timeout=5)
            if response.status_code == 200:
                return gravatar_url
        except:
            pass
        return None
    
    def comprehensive_scan(self, email):
        """Полная проверка email"""
        print(f"\n[EMAIL BREACHER] Поиск информации для: {email}")
        print("=" * 60)
        
        results = {}
        
        # Проверка Scylla
        print("🔍 Проверяем Scylla...")
        scylla_data = self.check_scylla(email)
        if scylla_data:
            results['scylla'] = scylla_data
            print("✅ Найдены данные в Scylla")
        
        # Проверка Intelligence X
        print("🔍 Проверяем Intelligence X...")
        intelx_data = self.check_intelx(email)
        if intelx_data:
            results['intelx'] = intelx_data
            print("✅ Найдены данные в Intelligence X")
        
        # Проверка LeakLooker
        print("🔍 Проверяем LeakLooker...")
        leaklooker_data = self.check_leaklooker(email)
        if leaklooker_data:
            results['leaklooker'] = leaklooker_data
            print("✅ Найдены данные в LeakLooker")
        
        # Проверка Dehashed
        print("🔍 Проверяем Dehashed...")
        dehashed_data = self.check_dehashed(email)
        if dehashed_data:
            results['dehashed'] = dehashed_data
            print("✅ Найдены данные в Dehashed")
        
        # Проверка социальных сетей
        print("🔍 Проверяем социальные сети...")
        social_data = self.check_social_media(email)
        if social_data:
            results['social_media'] = social_data
            print("✅ Найдены упоминания в соцсетях")
        
        # Проверка Gravatar
        print("🔍 Проверяем Gravatar...")
        gravatar_data = self.check_gravatar(email)
        if gravatar_data:
            results['gravatar'] = gravatar_data
            print("✅ Найден Gravatar профиль")
        
        # Вывод результатов
        print("\n" + "=" * 60)
        print("РЕЗУЛЬТАТЫ ПРОВЕРКИ EMAIL:")
        print("=" * 60)
        
        for source, data in results.items():
            print(f"\n--- {source.upper()} ---")
            if data:
                if isinstance(data, dict):
                    print(f"Найдено записей: {len(data)}")
                    for key, value in list(data.items())[:3]:
                        print(f"  {key}: {value}")
                else:
                    print(data)
        
        if not results:
            print("\n❌ Данные не найдены в проверенных базах")
        
        # Сохранение результатов
        self.save_results(email, results)
    
    def save_results(self, email, results):
        """Сохранение результатов в файл"""
        filename = f"email_results_{email.replace('@', '_at_')}.json"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            print(f"\n💾 Результаты сохранены в файл: {filename}")
        except Exception as e:
            print(f"\n❌ Ошибка сохранения: {e}")