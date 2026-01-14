import socket
import requests

class WHOISLookup:
    def get_whois_info(self, ip):
        try:
            socket.inet_aton(ip)
            print(f"\n[WHOIS] Поиск информации для IP: {ip}")
            print("=" * 50)
            url = f"http://ip-api.com/json/{ip}"
            response = requests.get(url, timeout=10)
            data = response.json()
            if data['status'] == 'success':
                print("✓ Информация найдена:")
                print(f"  Страна: {data.get('country', 'N/A')}")
                print(f"  Город: {data.get('city', 'N/A')}")
                print(f"  Провайдер: {data.get('isp', 'N/A')}")
                print(f"  Организация: {data.get('org', 'N/A')}")
            else:
                print("✗ Ошибка при получении информации")
        except:
            print("✗ Ошибка: Неверный формат IP адреса")