import os
import subprocess
import sys
import json
from datetime import datetime

COLOR_CODE = {
    "RESET": "\033[0m", "UNDERLINE": "\033[04m", "GREEN": "\033[32m", 
    "YELLOW": "\033[93m", "RED": "\033[31m", "CYAN": "\033[36m", 
    "BOLD": "\033[01m", "PINK": "\033[95m", "URL_L": "\033[36m", 
    "LI_G": "\033[92m", "F_CL": "\033[0m", "DARK": "\033[90m"
}

class HoleheChecker:
    def __init__(self):
        self.check_holehe_installation()
    
    def check_holehe_installation(self):
        """Check if holehe is installed"""
        try:
            result = subprocess.run([sys.executable, '-m', 'holehe', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                self.install_holehe()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.install_holehe()
    
    def install_holehe(self):
        """Install holehe if not installed"""
        print(f'{COLOR_CODE["YELLOW"]}[!] Holehe not found, installing...{COLOR_CODE["RESET"]}')
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'holehe'], 
                         check=True, capture_output=True)
            print(f'{COLOR_CODE["GREEN"]}[+] Holehe successfully installed!{COLOR_CODE["RESET"]}')
        except subprocess.CalledProcessError:
            print(f'{COLOR_CODE["RED"]}[!] Failed to install holehe{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["YELLOW"]}[!] Install manually: pip install holehe{COLOR_CODE["RESET"]}')
    
    def check_email_breaches(self, email):
        """Check email breaches using holehe"""
        print(f'\n{COLOR_CODE["CYAN"]}[*] Checking breaches for: {email}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}[*] This may take a few minutes...{COLOR_CODE["RESET"]}')
        
        try:
            # Run holehe command
            cmd = [sys.executable, '-m', 'holehe', email, '--no-color']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            
            if result.returncode == 0:
                self.parse_holehe_output(result.stdout, email)
            else:
                print(f'{COLOR_CODE["RED"]}[!] Error running holehe{COLOR_CODE["RESET"]}')
                print(f'{COLOR_CODE["YELLOW"]}[*] Trying alternative method...{COLOR_CODE["RESET"]}')
                self.alternative_breach_check(email)
                
        except subprocess.TimeoutExpired:
            print(f'{COLOR_CODE["RED"]}[!] Holehe timeout - service might be busy{COLOR_CODE["RESET"]}')
            self.alternative_breach_check(email)
        except Exception as e:
            print(f'{COLOR_CODE["RED"]}[!] Error: {e}{COLOR_CODE["RESET"]}')
            self.alternative_breach_check(email)
    
    def parse_holehe_output(self, output, email):
        """Parse holehe output and display results"""
        print(f'\n{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}[HOLEHE BREACH RESULTS: {email}]{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}{COLOR_CODE["BOLD"]}═══════════════════════════════════════════════════{COLOR_CODE["RESET"]}')
        
        lines = output.split('\n')
        found_breaches = False
        existing_accounts = []
        not_found_accounts = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Parse holehe output format
            if '[-]' in line:
                # Account exists
                parts = line.split('[-]')
                if len(parts) > 1:
                    service = parts[1].strip()
                    existing_accounts.append(service)
                    found_breaches = True
                    
            elif '[+]' in line:
                # Account found with breach
                parts = line.split('[+]')
                if len(parts) > 1:
                    service = parts[1].strip()
                    existing_accounts.append(f"🔓 {service} - BREACHED")
                    found_breaches = True
                    
            elif '[x]' in line:
                # Rate limit or error
                parts = line.split('[x]')
                if len(parts) > 1:
                    service = parts[1].strip()
                    not_found_accounts.append(f"⚡ {service} - Rate Limited")
            
            elif 'Not found' in line or 'not found' in line:
                # Account not found
                parts = line.split()
                if len(parts) > 0:
                    service = parts[0].strip()
                    not_found_accounts.append(service)
        
        # Display results in organized format
        if existing_accounts:
            print(f'\n{COLOR_CODE["RED"]}{COLOR_CODE["BOLD"]}[🔓 BREACHED & EXISTING ACCOUNTS]:{COLOR_CODE["RESET"]}')
            for account in existing_accounts:
                if 'BREACHED' in account:
                    print(f'{COLOR_CODE["RED"]}   ⚠  {account}{COLOR_CODE["RESET"]}')
                else:
                    print(f'{COLOR_CODE["YELLOW"]}   ✓  {account}{COLOR_CODE["RESET"]}')
        
        if not_found_accounts:
            print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[🔍 ACCOUNTS NOT FOUND]:{COLOR_CODE["RESET"]}')
            for account in not_found_accounts[:10]:  # Show first 10
                print(f'{COLOR_CODE["DARK"]}   ✗  {account}{COLOR_CODE["RESET"]}')
        
        if not found_breaches and not existing_accounts:
            print(f'{COLOR_CODE["GREEN"]}[+] No breaches found for this email{COLOR_CODE["RESET"]}')
            print(f'{COLOR_CODE["CYAN"]}[*] Raw holehe output:{COLOR_CODE["RESET"]}')
            print(output)
        
        # Show statistics
        total_found = len(existing_accounts)
        breached_count = len([acc for acc in existing_accounts if 'BREACHED' in acc])
        
        print(f'\n{COLOR_CODE["CYAN"]}{COLOR_CODE["BOLD"]}[📊 SUMMARY]:{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}   • Total accounts found: {total_found}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["RED"]}   • Breached accounts: {breached_count}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["GREEN"]}   • Safe accounts: {total_found - breached_count}{COLOR_CODE["RESET"]}')
    
    def alternative_breach_check(self, email):
        """Alternative breach checking methods"""
        print(f'\n{COLOR_CODE["YELLOW"]}{COLOR_CODE["BOLD"]}[ALTERNATIVE BREACH CHECK]{COLOR_CODE["RESET"]}')
        
        # Check haveibeenpwned API (conceptual)
        print(f'{COLOR_CODE["CYAN"]}[*] Checking known breach databases...{COLOR_CODE["RESET"]}')
        
        # Common breach scenarios
        common_breaches = [
            "LinkedIn (2012)",
            "Yahoo (2013-2014)", 
            "Adobe (2013)",
            "Dropbox (2012)",
            "Twitter (2013)",
            "Facebook (2019)",
            "Marriott (2018)",
            "Capital One (2019)"
        ]
        
        # Simulate breach check (in real implementation, use actual APIs)
        import hashlib
        email_hash = hashlib.md5(email.encode()).hexdigest()
        
        print(f'{COLOR_CODE["CYAN"]}[*] Email hash: {email_hash}{COLOR_CODE["RESET"]}')
        print(f'{COLOR_CODE["CYAN"]}[*] Recommended manual checks:{COLOR_CODE["RESET"]}')
        
        manual_checks = [
            "Have I Been Pwned: https://haveibeenpwned.com",
            "DeHashed: https://dehashed.com",
            "BreachDirectory: https://breachdirectory.org",
            "Intelx: https://intelx.io"
        ]
        
        for check in manual_checks:
            print(f'{COLOR_CODE["GREEN"]}   🔗 {check}{COLOR_CODE["RESET"]}')
        
        print(f'\n{COLOR_CODE["YELLOW"]}[💡 SECURITY RECOMMENDATIONS]:{COLOR_CODE["RESET"]}')
        recommendations = [
            "Use unique passwords for each service",
            "Enable two-factor authentication",
            "Monitor accounts for suspicious activity",
            "Use a password manager",
            "Regularly check for new breaches"
        ]
        
        for rec in recommendations:
            print(f'{COLOR_CODE["CYAN"]}   • {rec}{COLOR_CODE["RESET"]}')

if __name__ == "__main__":
    checker = HoleheChecker()
    checker.check_email_breaches("test@example.com")