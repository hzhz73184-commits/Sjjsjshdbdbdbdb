import requests
import json
import time
from datetime import datetime

COLOR_CODE = {
    "RESET": "\033[0m", "GREEN": "\033[32m", "YELLOW": "\033[93m",
    "RED": "\033[31m", "CYAN": "\033[36m", "BOLD": "\033[01m",
    "DARK": "\033[90m", "BLUE": "\033[34m"
}

class VKAPITools:
    def __init__(self):
        self.token = '0af157510af157510af15751aa0a89e69600af10af157516a0bc15996e74fe2b440998c'
        self.api_ver = '5.131'
        self.base_url = 'https://api.vk.com/method/'
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'Mozilla/5.0'})
    
    def api_call(self, method, params):
        params['access_token'] = self.token
        params['v'] = self.api_ver
        
        try:
            resp = self.session.get(f'{self.base_url}{method}', params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if 'error' in data:
                    return {'error': True, 'msg': data['error'].get('error_msg', 'Unknown')}
                return {'ok': True, 'data': data.get('response', {})}
            return {'error': True, 'msg': f'HTTP {resp.status_code}'}
        except:
            return {'error': True, 'msg': 'Request failed'}
    
    def get_user(self, user_id):
        fields = ('first_name,last_name,sex,bdate,city,country,photo_max_orig,'
                  'home_town,domain,has_mobile,contacts,site,education,status,'
                  'last_seen,followers_count,relation,interests,about')
        
        result = self.api_call('users.get', {'user_ids': user_id, 'fields': fields})
        
        if result.get('ok'):
            users = result['data']
            if users:
                self.show_user(users[0])
                return users[0]
        else:
            print(f'{COLOR_CODE["RED"]}[!] {result.get("msg")}{COLOR_CODE["RESET"]}')
        return None
    
    def show_user(self, user):
        print(f'\n{COLOR_CODE["GREEN"]}{"="*60}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}INFORMATION ABOUT USER{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{"="*60}{COLOR_CODE["RESET"]}')
        
        print(f'{COLOR_CODE["YELLOW"]}BASIC INFO:{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}  ID:{COLOR_CODE["RESET"]} {user.get("id", "N/A")}')
        print(f'{COLOR_CODE["CYAN"]}  Name:{COLOR_CODE["RESET"]} {user.get("first_name", "N/A")}')
        print(f'{COLOR_CODE["CYAN"]}  Surname:{COLOR_CODE["RESET"]} {user.get("last_name", "N/A")}')
        print(f'{COLOR_CODE["CYAN"]}  Link:{COLOR_CODE["RESET"]} https://vk.com/{user.get("domain", f"id{user.get("id", "")}")}')
        
        sex = {1: 'Female', 2: 'Male', 0: 'Not specified'}.get(user.get('sex'), 'N/A')
        print(f'{COLOR_CODE["CYAN"]}  Gender:{COLOR_CODE["RESET"]} {sex}')
        
        if user.get('bdate'):
            print(f'{COLOR_CODE["CYAN"]}  Birthday:{COLOR_CODE["RESET"]} {user["bdate"]}')
        
        if user.get('city'):
            print(f'{COLOR_CODE["CYAN"]}  City:{COLOR_CODE["RESET"]} {user["city"].get("title", "N/A")}')
        
        if user.get('country'):
            print(f'{COLOR_CODE["CYAN"]}  Country:{COLOR_CODE["RESET"]} {user["country"].get("title", "N/A")}')
        
        if user.get('mobile_phone'):
            print(f'{COLOR_CODE["CYAN"]}  Phone:{COLOR_CODE["RESET"]} {user["mobile_phone"]}')
        
        if user.get('site'):
            print(f'{COLOR_CODE["CYAN"]}  Website:{COLOR_CODE["RESET"]} {user["site"]}')
        
        relation_map = {1: 'Single', 2: 'In relationship', 3: 'Engaged',
                        4: 'Married', 5: 'Complicated', 6: 'Actively searching',
                        7: 'In love', 8: 'Civil union'}
        if user.get('relation'):
            rel = relation_map.get(user['relation'], f'Code: {user["relation"]}')
            print(f'{COLOR_CODE["CYAN"]}  Relationship:{COLOR_CODE["RESET"]} {rel}')
        
        if user.get('last_seen'):
            ls = user['last_seen']
            if ls.get('time'):
                dt = datetime.fromtimestamp(ls['time']).strftime('%Y-%m-%d %H:%M')
                print(f'{COLOR_CODE["CYAN"]}  Last seen:{COLOR_CODE["RESET"]} {dt}')
        
        if user.get('followers_count'):
            print(f'{COLOR_CODE["CYAN"]}  Followers:{COLOR_CODE["RESET"]} {user["followers_count"]}')
        
        if user.get('about'):
            print(f'{COLOR_CODE["CYAN"]}  About:{COLOR_CODE["RESET"]} {user["about"]}')
        
        print(f'{COLOR_CODE["GREEN"]}{"="*60}{COLOR_CODE["RESET"]}\n')
    
    def get_friends_list(self, user_id, limit=50):
        result = self.api_call('friends.get', {
            'user_id': user_id,
            'count': limit,
            'fields': 'first_name,last_name'
        })
        
        if result.get('ok'):
            data = result['data']
            count = data.get('count', 0)
            items = data.get('items', [])
            
            print(f'{COLOR_CODE["GREEN"]}[+] Friends: {count}{COLOR_CODE["RESET"]}')
            
            if items:
                print(f'{COLOR_CODE["CYAN"]}RECENT FRIENDS:{COLOR_CODE["RESET"]}')
                for i, friend in enumerate(items[:10], 1):
                    name = f"{friend.get('first_name')} {friend.get('last_name')}"
                    print(f'{COLOR_CODE["YELLOW"]}  {i}.{COLOR_CODE["RESET"]} {name}')
            
            return items
        return []
    
    def get_followers_list(self, user_id, limit=30):
        result = self.api_call('users.getFollowers', {
            'user_id': user_id,
            'count': limit
        })
        
        if result.get('ok'):
            data = result['data']
            count = data.get('count', 0)
            print(f'{COLOR_CODE["GREEN"]}[+] Followers: {count}{COLOR_CODE["RESET"]}')
            return count
        return 0
    
    def get_groups_list(self, user_id, limit=20):
        result = self.api_call('groups.get', {
            'user_id': user_id,
            'extended': 1,
            'count': limit
        })
        
        if result.get('ok'):
            data = result['data']
            count = data.get('count', 0)
            items = data.get('items', [])
            
            print(f'{COLOR_CODE["GREEN"]}[+] Groups: {count}{COLOR_CODE["RESET"]}')
            
            if items:
                print(f'{COLOR_CODE["CYAN"]}POPULAR GROUPS:{COLOR_CODE["RESET"]}')
                for i, group in enumerate(items[:5], 1):
                    name = group.get('name', 'No name')
                    print(f'{COLOR_CODE["YELLOW"]}  {i}.{COLOR_CODE["RESET"]} {name}')
            
            return items
        return []
    
    def get_photos_list(self, user_id, limit=20):
        result = self.api_call('photos.get', {
            'owner_id': user_id,
            'album_id': 'profile',
            'count': limit
        })
        
        if result.get('ok'):
            data = result['data']
            count = data.get('count', 0)
            print(f'{COLOR_CODE["GREEN"]}[+] Photos: {count}{COLOR_CODE["RESET"]}')
            return count
        return 0
    
    def get_wall_posts_list(self, user_id, limit=15):
        result = self.api_call('wall.get', {
            'owner_id': user_id,
            'count': limit
        })
        
        if result.get('ok'):
            data = result['data']
            count = data.get('count', 0)
            items = data.get('items', [])
            
            print(f'{COLOR_CODE["GREEN"]}[+] Posts: {count}{COLOR_CODE["RESET"]}')
            
            if items:
                print(f'{COLOR_CODE["CYAN"]}RECENT POSTS:{COLOR_CODE["RESET"]}')
                for i, post in enumerate(items[:3], 1):
                    if post.get('text'):
                        text = post['text'][:80] + '...' if len(post['text']) > 80 else post['text']
                        print(f'{COLOR_CODE["YELLOW"]}  {i}.{COLOR_CODE["RESET"]} {text}')
            
            return count
        return 0
    
    def search_users_by_name(self, query, limit=15):
        result = self.api_call('users.search', {
            'q': query,
            'count': limit,
            'fields': 'city',
            'has_photo': 1
        })
        
        if result.get('ok'):
            data = result['data']
            count = data.get('count', 0)
            items = data.get('items', [])
            
            print(f'{COLOR_CODE["GREEN"]}[+] Found users: {count}{COLOR_CODE["RESET"]}')
            
            if items:
                print(f'{COLOR_CODE["CYAN"]}SEARCH RESULTS:{COLOR_CODE["RESET"]}')
                for i, user in enumerate(items[:10], 1):
                    name = f"{user.get('first_name')} {user.get('last_name')}"
                    city = user.get('city', {}).get('title', 'N/A')
                    print(f'{COLOR_CODE["YELLOW"]}  {i}.{COLOR_CODE["RESET"]} {name} ({city})')
            
            return items
        return []
    
    def get_mutual_friends_list(self, user1, user2):
        result = self.api_call('friends.getMutual', {
            'source_uid': user1,
            'target_uid': user2
        })
        
        if result.get('ok'):
            mutual = result['data']
            count = len(mutual)
            print(f'{COLOR_CODE["GREEN"]}[+] Mutual friends: {count}{COLOR_CODE["RESET"]}')
            return count
        return 0
    
    def full_search(self, user_id):
        print(f'{COLOR_CODE["GREEN"]}{"="*60}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}FULL SEARCH FOR ID: {user_id}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{"="*60}{COLOR_CODE["RESET"]}')
        
        start = time.time()
        
        user = self.get_user(user_id)
        
        if user:
            print(f'{COLOR_CODE["YELLOW"]}[~] Getting additional data...{COLOR_CODE["RESET"]}\n')
            
            self.get_friends_list(user_id)
            self.get_followers_list(user_id)
            self.get_groups_list(user_id)
            self.get_photos_list(user_id)
            self.get_wall_posts_list(user_id)
            
            end = time.time()
            print(f'\n{COLOR_CODE["GREEN"]}[+] Search completed in {end - start:.1f} seconds{COLOR_CODE["RESET"]}')
        else:
            print(f'{COLOR_CODE["RED"]}[!] User not found{COLOR_CODE["RESET"]}')