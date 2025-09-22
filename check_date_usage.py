"""
Vérifie que tous les fichiers utilisent le service centralisé de dates
"""

import os
import re

# Configurer le répertoire racine
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

# Pattern pour détecter les dates codées en dur
HARDCODED_DATE_PATTERN = r"(?:January|February|March|April|May|June|July|August|September|October|November|December) (?:\d{4}|\d{1,2}, \d{4})"

def check_hardcoded_dates():
    """
    Scan tous les fichiers .py pour détecter les dates codées en dur
    """
    report = {
        'hardcoded_dates_found': False,
        'details': {}
    }
    
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    matches = re.finditer(HARDCODED_DATE_PATTERN, content)
                    
                    if matches:
                        report['hardcoded_dates_found'] = True
                        report['details'][file_path] = []
                        
                        for match in matches:
                            report['details'][file_path].append({
                                'line': content.count('\n', 0, match.start()) + 1,
                                'date': match.group(0)
                            })
    
    if report['hardcoded_dates_found']:
        print("⚠️ Hardcoded dates found:")
        for file, dates in report['details'].items():
            print(f"- {file}")
            for date_info in dates:
                print(f"  Line {date_info['line']}: {date_info['date']}")
    else:
        print("✅ No hardcoded dates found")
    
    return report

if __name__ == '__main__':
    check_hardcoded_dates()
