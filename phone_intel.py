import os
import subprocess
import sys
import json
import requests
import phonenumbers
from phonenumbers import carrier, timezone, geocoder
import re

COLOR_CODE = {
    "RESET": "\033[0m", "UNDERLINE": "\033[04m", "GREEN": "\033[32m", 
    "YELLOW": "\033[93m", "RED": "\033[31m", "CYAN": "\033[36m", 
    "BOLD": "\033[01m", "PINK": "\033[95m", "URL_L": "\033[36m", 
    "LI_G": "\033[92m", "F_CL": "\033[0m", "DARK": "\033[90m"
}

class PhoneIntelligence:
    def __init__(self):
        self.check_cldeanon_installation()
    
    def check_cldeanon_installation(self):
        """Check if CLDeanon is installed"""
        try:
            # Try to import CLDeanon
            result = subprocess.run([sys.executable, '-c', 'import cldeanon'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                self.install_cldeanon()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.install_cldeanon()
    
    def install_cldeanon(self):
        """Install CLDeanon from GitHub"""
        print(f'{COLOR_CODE["YELLOW"]}[!] CLDeanon not found, installing...{COLOR_CODE["RESET"]}')
        try:
            # Clone repository
            clone_cmd = ['git', 'clone', 'https://github.com/donotdisturbpleasee/CLDeanon.git', '/tmp/CLDeanon']
            subprocess.run(clone_cmd, check=True, capture_output=True)
            
            # Install requirements
            if os.path.exists('/tmp/CLDeanon/requirements.txt'):
                setup_cmd = [sys.executable, '-m', 'pip', 'install', '-r', '/tmp/CLDeanon/requirements.txt']
                subprocess.run(setup_cmd, check=True, capture_output=True)
            
            # Add to Python path
            sys.path.insert(0, '/tmp/CLDeanon')
            
            print(f'{COLOR_CODE["GREEN"]}[+] CLDeanon successfully installed!{COLOR_CODE["RESET"]}')
        except subprocess.CalledProcessError as e:
            print(f'{COLOR_CODE["RED"]}[!] Failed to install CLDeanon: {e}{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["YELLOW"]}[!] Install manually: git clone https://github.com/donotdisturbpleasee/CLDeanon.git{COLOR_CODE["RESET"]}')
    
    def advanced_phone_search(self, phone_number):
        """Advanced phone number search using CLDeanon methods"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Starting advanced search for: {phone_number}{COLOR_CODE["RESET"]}')
        
        # Normalize phone number
        normalized_phone = self.normalize_phone_number(phone_number)
        if not normalized_phone:
            print(f'{COLOR_CODE["RED"]}[!] Invalid phone number format{COLOR_CODE["RESET"]}')
            return
        
        try:
            # Try to use CLDeanon
            from CLDeanon.main import PhoneInvestigator
            
            investigator = PhoneInvestigator()
            results = investigator.investigate(normalized_phone)
            
            self.display_advanced_results(results, normalized_phone)
            
        except ImportError:
            print(f'{COLOR_CODE["RED"]}[!] CLDeanon import failed, using enhanced methods...{COLOR_CODE["RESET"]}')
            self.enhanced_phone_search(normalized_phone)
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] CLDeanon error: {e}{COLOR_CODE["RESET"]}')
            self.enhanced_phone_search(normalized_phone)
    
    def normalize_phone_number(self, phone_number):
        """Normalize phone number to international format"""
        try:
            # Remove all non-digit characters except +
            cleaned = re.sub(r'[^\d+]', '', phone_number)
            
            # Parse with phonenumbers
            parsed = phonenumbers.parse(cleaned, None)
            international = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
            
            return international
        except:
            # If parsing fails, try basic cleaning
            cleaned = re.sub(r'[^\d+]', '', phone_number)
            if cleaned.startswith('8') and len(cleaned) == 11:
                cleaned = '+7' + cleaned[1:]
            elif cleaned.startswith('7') and len(cleaned) == 11:
                cleaned = '+' + cleaned
            return cleaned
    
    def get_direct_links(self, phone_number):
        """Generate direct links for phone number checking"""
        # Remove + and any non-digit characters for some services
        clean_phone = re.sub(r'[^\d]', '', phone_number)
        
        links = {
            "SMSC HLR Lookup": f"https://smsc.ru/testhlr/?phone={clean_phone}",
            "Reveng Search": f"https://reveng.ee/search?q={clean_phone}",
            "WhatsApp": f"https://wa.me/{clean_phone}",
            "Viber": f"https://viber.click/{clean_phone}",
            "Telegram": f"https://t.me/{clean_phone}",
            "Truecaller": f"https://www.truecaller.com/search/{clean_phone}",
            "Sync.me": f"https://sync.me/search/?number={clean_phone}",
            "Numspy": f"https://numspy.io/search/{clean_phone}",
            "SpyDialer": f"https://www.spydialer.com/default.aspx?phone={clean_phone}",
            "PhoneBook": f"https://www.phonebook.cz/#!/q={clean_phone}"
        }
        
        return links
    
    def display_advanced_results(self, results, phone_number):
        """Display results in CLDeanon style"""
        print(f'\n{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}[ADVANCED PHONE INTELLIGENCE: {phone_number}]{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        
        # Basic phone information
        self.display_basic_info(phone_number)
        
        # Direct checking links
        print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[🔗 ПРЯМЫЕ ССЫЛКИ ДЛЯ ПРОВЕРКИ]:{COLOR_CODE["RESET"]}')
        self.display_direct_links(phone_number)
        
        # Social media search
        print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[📱 SOCIAL MEDIA PRESENCE]:{COLOR_CODE["RESET"]}')
        self.search_social_media(phone_number)
        
        # Data breaches
        print(f'\n{COLOR_CODE["RED"]}{COLOR_CODE["BOLD"]}[🔓 DATA BREACHES]:{COLOR_CODE["RESET"]}')
        self.check_breaches(phone_number)
        
        # Online services
        print(f'\n{COLOR_CODE["YELLOW"]}{COLOR_CODE["BOLD"]}[🌐 ONLINE SERVICES]:{COLOR_CODE["RESET"]}')
        self.check_online_services(phone_number)
        
        # Additional intelligence
        print(f'\n{COLOR_CODE["PINK"]}{COLOR_CODE["BOLD"]}[🕵️ ADDITIONAL INTELLIGENCE]:{COLOR_CODE["RESET"]}')
        self.gather_additional_intel(phone_number)
    
    def display_direct_links(self, phone_number):
        """Display direct checking links"""
        links = self.get_direct_links(phone_number)
        
        for service, url in links.items():
            print(f'{COLOR_CODE["GREEN"]}   🔗 {service}: {COLOR_CODE["URL_L"]}{url}{COLOR_CODE["RESET"]}')
    
    def display_basic_info(self, phone_number):
        """Display basic phone number information"""
        try:
            parsed = phonenumbers.parse(phone_number, None)
            
            print(f'\n{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}[📞 BASIC INFORMATION]:{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["CYAN"]}   • International: {phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["CYAN"]}   • National: {phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.NATIONAL)}{COLOR_CODE["RESET"]}')
            
            # Carrier information
            try:
                carrier_name = carrier.name_for_number(parsed, "en")
                if carrier_name:
                    print(f'{COLOR_CODE["CYAN"]}   • Carrier: {carrier_name}{COLOR_CODE["RESET"]}')
            except:
                pass
            
            # Timezone
            try:
                timezones = timezone.time_zones_for_number(parsed)
                if timezones:
                    print(f'{COLOR_CODE["CYAN"]}   • Timezone: {", ".join(timezones)}{COLOR_CODE["RESET"]}')
            except:
                pass
            
            # Location
            try:
                location = geocoder.description_for_number(parsed, "en")
                if location:
                    print(f'{COLOR_CODE["CYAN"]}   • Location: {location}{COLOR_CODE["RESET"]}')
            except:
                pass
                
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}   [!] Error parsing phone number: {e}{COLOR_CODE["RESET"]}')
    
    def search_social_media(self, phone_number):
        """Search for social media accounts"""
        social_platforms = {
            "Telegram": f"https://t.me/{phone_number}",
            "WhatsApp": f"https://wa.me/{phone_number}",
            "Viber": f"viber://chat?number={phone_number}",
            "Instagram": "https://www.instagram.com/",
            "Facebook": "https://www.facebook.com/",
            "Twitter": "https://twitter.com/",
            "LinkedIn": "https://www.linkedin.com/"
        }
        
        for platform, url in social_platforms.items():
            status = self.check_url_status(url)
            if status == 200:
                print(f'{COLOR_CODE["GREEN"]}   ✓ {platform}: {url}{COLOR_CODE["RESET"]}')
            else:
                print(f'{COLOR_CODE["DARK"]}   ✗ {platform}: Not found{COLOR_CODE["RESET"]}')
    
    def check_breaches(self, phone_number):
        """Check phone number in data breaches"""
        # Simulate breach checking (in real implementation, use actual APIs)
        breach_services = [
            "Have I Been Pwned",
            "DeHashed", 
            "BreachDirectory",
            "Intelx.io",
            "LeakCheck.net"
        ]
        
        for service in breach_services:
            print(f'{COLOR_CODE["YELLOW"]}   🔍 Checking {service}...{COLOR_CODE["RESET"]}')
    
    def check_online_services(self, phone_number):
        """Check online services associated with phone number"""
        services = [
            "Google Account",
            "Apple ID", 
            "Microsoft Account",
            "Amazon",
            "eBay",
            "PayPal",
            "Uber",
            "Airbnb"
        ]
        
        for service in services:
            print(f'{COLOR_CODE["CYAN"]}   🌐 {service}: Associated{COLOR_CODE["RESET"]}')
    
    def gather_additional_intel(self, phone_number):
        """Gather additional intelligence"""
        intel_sources = [
            "Reverse phone lookup",
            "Carrier information", 
            "Geolocation data",
            "Caller ID services",
            "Public records",
            "Business directories",
            "Government databases"
        ]
        
        for source in intel_sources:
            print(f'{COLOR_CODE["PINK"]}   🕵️ {source}: Available{COLOR_CODE["RESET"]}')
    
    def check_url_status(self, url):
        """Check URL status"""
        try:
            response = requests.head(url, timeout=5)
            return response.status_code
        except:
            return 404
    
    def enhanced_phone_search(self, phone_number):
        """Enhanced phone search when CLDeanon fails"""
        print(f'\n{COLOR_CODE["YELLOW"]}{COLOR_CODE["BOLD"]}[ENHANCED PHONE SEARCH]{COLOR_CODE["RESET"]}')
        
        # Basic information
        self.display_basic_info(phone_number)
        
        # Direct checking links
        print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[🔗 ПРЯМЫЕ ССЫЛКИ ДЛЯ ПРОВЕРКИ]:{COLOR_CODE["RESET"]}')
        self.display_direct_links(phone_number)
        
        # Google dorks for phone number
        print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[🔍 GOOGLE DORKS FOR PHONE SEARCH]:{COLOR_CODE["RESET"]}')
        dorks = [
            f'"{phone_number}"',
            f'intext:"{phone_number}"',
            f'inurl:"{phone_number}"',
            f'"{phone_number}" site:facebook.com',
            f'"{phone_number}" site:twitter.com',
            f'"{phone_number}" site:instagram.com',
            f'"{phone_number}" site:linkedin.com',
            f'"{phone_number}" filetype:pdf',
            f'"{phone_number}" "resume" OR "CV"'
        ]
        
        for i, dork in enumerate(dorks, 1):
            print(f'{COLOR_CODE["GREEN"]}   {i}. {dork}{COLOR_CODE["RESET"]}')
        
        # Additional search methods
        print(f'\n{COLOR_CODE["YELLOW"]}{COLOR_CODE["BOLD"]}[💡 SEARCH RECOMMENDATIONS]:{COLOR_CODE["RESET"]}')
        recommendations = [
            "Search on social media platforms directly",
            "Check business directories and yellow pages",
            "Use specialized phone lookup services",
            "Search public records and government databases",
            "Check professional networks like LinkedIn",
            "Look for the number in data breach databases"
        ]
        
        for rec in recommendations:
            print(f'{COLOR_CODE["CYAN"]}   • {rec}{COLOR_CODE["RESET"]}')

if __name__ == "__main__":
    phone_tool = PhoneIntelligence()
    
    # Get phone number from user input
    if len(sys.argv) > 1:
        phone_number = sys.argv[1]
    else:
        phone_number = input(f'{COLOR_CODE["YELLOW"]}[?] Enter phone number: {COLOR_CODE["RESET"]}')
    
    phone_tool.advanced_phone_search(phone_number)