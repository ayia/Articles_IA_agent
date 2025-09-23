#!/usr/bin/env python3
"""
Script pour générer un article forex en utilisant CrewAI
Appelle la fonction generate_article_with_crewai avec la catégorie forex
"""

import os
import sys
import json
from datetime import datetime

# Ajouter le répertoire courant au path pour les imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Importer la fonction depuis api_crewai_generator
from api_crewai_generator import generate_article_with_crewai

def main():
    """
    Fonction principale pour générer un article forex
    """
    print("🚀 Démarrage de la génération d'article forex...")
    print(f"⏰ Heure de début: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    try:
        # Appeler la fonction avec la catégorie forex
        result = generate_article_with_crewai(category="forex")
        
        print("✅ Génération terminée avec succès!")
        print("-" * 60)
        
        # Afficher les résultats
        if result.get('success', False):
            article = result.get('article', {})
            print(f"📰 Titre: {article.get('title', 'N/A')}")
            print(f"📝 ID de l'article: {result.get('article_id', 'N/A')}")
            print(f"🏷️ Catégorie: {result.get('category', 'N/A')}")
            
            # Afficher le score SEO
            seo_audit = result.get('seo_audit', {})
            print(f"📊 Score SEO: {seo_audit.get('overall_score', 0)}/100")
            
            # Afficher les mots-clés principaux
            keywords = result.get('keyword_research', {})
            print(f"🔑 Mots-clés principaux: {', '.join(keywords.get('primary_keywords', [])[:3])}")
            
            # Sauvegarder le résultat dans un fichier JSON
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"forex_article_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Résultat sauvegardé dans: {filename}")
            
        else:
            print(f"❌ Erreur lors de la génération: {result.get('error', 'Unknown error')}")
            print(f"📄 Message: {result.get('message', 'No message')}")
            
    except Exception as e:
        print(f"❌ Erreur critique: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("-" * 60)
    print(f"⏰ Heure de fin: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
