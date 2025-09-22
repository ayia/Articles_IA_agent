"""
Script pour auditer tous les prompts du projet et vérifier les références à la fraîcheur des données
"""

import os
import re
from datetime import datetime

# Configurer le répertoire racine
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

# Expressions régulières pour détecter les prompts
PROMPT_PATTERNS = [
    r'PROMPT_INSTRUCTIONS = f?""".*?"""',
    r'goal=".*?"',
    r'description=".*?"'
]

# Critères de fraîcheur
FRESHNESS_KEYWORDS = [
    'recent',
    'current',
    'fresh',
    'last 24 hours',
    'last 7 days',
    'today',
    'september 2025',
    'real-time'
]

def audit_prompts():
    """
    Audit tous les fichiers .py du projet pour vérifier les références à la fraîcheur
    """
    audit_report = {
        'timestamp': datetime.now().isoformat(),
        'files_audited': 0,
        'prompts_checked': 0,
        'prompts_with_freshness': 0,
        'prompts_without_freshness': [],
        'details': {}
    }
    
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                audit_report['files_audited'] += 1
                audit_report['details'][file_path] = {
                    'prompts': [],
                    'status': 'ok'
                }
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Rechercher des prompts
                    for pattern in PROMPT_PATTERNS:
                        matches = re.finditer(pattern, content, re.DOTALL)
                        for match in matches:
                            prompt = match.group(0)
                            audit_report['prompts_checked'] += 1
                            
                            # Vérifier les mots-clés de fraîcheur
                            has_freshness = any(keyword in prompt.lower() for keyword in FRESHNESS_KEYWORDS)
                            
                            audit_report['details'][file_path]['prompts'].append({
                                'content': prompt[:200] + '...' if len(prompt) > 200 else prompt,
                                'has_freshness': has_freshness
                            })
                            
                            if has_freshness:
                                audit_report['prompts_with_freshness'] += 1
                            else:
                                audit_report['prompts_without_freshness'].append({
                                    'file': file_path,
                                    'prompt': prompt[:500]
                                })
    
    # Générer un rapport
    print(f"Audit completed at {audit_report['timestamp']}")
    print(f"Files audited: {audit_report['files_audited']}")
    print(f"Prompts checked: {audit_report['prompts_checked']}")
    print(f"Prompts with freshness requirements: {audit_report['prompts_with_freshness']}")
    print(f"Prompts without freshness requirements: {len(audit_report['prompts_without_freshness'])}")
    
    if audit_report['prompts_without_freshness']:
        print("\n⚠️ Prompts without freshness requirements:")
        for item in audit_report['prompts_without_freshness']:
            print(f"- File: {item['file']}")
            print(f"  Prompt: {item['prompt'][:100]}...")
    
    return audit_report

if __name__ == '__main__':
    audit_prompts()
