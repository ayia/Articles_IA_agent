# 🔑 Configuration des Clés API - TreadinAdvisor News Generation

## 📋 Clés API Requises

### 🔴 **Obligatoires pour le fonctionnement de base**

1. **DEEPSEEK_API_KEY** - Génération d'articles IA
   - 🌐 Site: https://platform.deepseek.com/
   - 💰 Coût: ~$0.001 par 1K tokens
   - 🎯 Usage: Génération de contenu principal

2. **FRED_API_KEY** - Données économiques en temps réel
   - 🌐 Site: https://fred.stlouisfed.org/docs/api/api_key.html
   - 💰 Coût: **GRATUIT**
   - 🎯 Usage: Validation des données économiques (inflation, chômage, taux)

3. **SERPER_API_KEY** - Recherche Google pour mots-clés
   - 🌐 Site: https://serper.dev/
   - 💰 Coût: **GRATUIT** (2,500 recherches/mois)
   - 🎯 Usage: Recherche de mots-clés SEO

### 🟡 **Optionnelles pour fonctionnalités avancées**

4. **HF_TOKEN** - Génération d'images
   - 🌐 Site: https://huggingface.co/settings/tokens
   - 💰 Coût: **GRATUIT**
   - 🎯 Usage: Génération d'images pour articles

5. **OPENAI_API_KEY** - Modèle alternatif
   - 🌐 Site: https://platform.openai.com/api-keys
   - 💰 Coût: Variable selon usage
   - 🎯 Usage: Fallback si DeepSeek indisponible

## 🚀 Installation Rapide

### 1. Copier le fichier de configuration
```bash
cp .env.example .env
```

### 2. Éditer le fichier .env
```bash
# Ouvrir avec votre éditeur préféré
notepad .env
# ou
code .env
```

### 3. Remplir les clés API
```env
# Remplacer "your_xxx_api_key_here" par vos vraies clés
DEEPSEEK_API_KEY=sk-votre-cle-deepseek-ici
FRED_API_KEY=votre-cle-fred-ici
SERPER_API_KEY=votre-cle-serper-ici
```

### 4. Vérifier la configuration
```bash
python check_api_keys.py
```

## 📖 Guide d'obtention des clés API

### 🏦 FRED API (Données Économiques) - **GRATUIT**
1. Aller sur https://fred.stlouisfed.org/docs/api/api_key.html
2. Cliquer "Request API Key"
3. Créer un compte gratuit
4. Remplir le formulaire (usage: "Educational/Research")
5. Recevoir la clé par email (instantané)

### 🤖 DeepSeek API (IA)
1. Aller sur https://platform.deepseek.com/
2. S'inscrire avec email
3. Aller dans "API Keys"
4. Créer une nouvelle clé
5. Ajouter du crédit (minimum $5)

### 🔍 Serper API (Recherche) - **GRATUIT**
1. Aller sur https://serper.dev/
2. S'inscrire avec Google/GitHub
3. Copier la clé depuis le dashboard
4. 2,500 recherches gratuites/mois

## 🧪 Test de Configuration

Après avoir configuré vos clés, lancez:

```bash
python check_api_keys.py
```

**Sortie attendue:**
```
✅ DeepSeek API: Configurée (sk-22523...)
✅ FRED API: Configurée (a1b2c3d4...)
✅ Serper API: Configurée (8e01633f...)
✅ FRED API: Fonctionnelle (dernière donnée: 2024-09-20)
✅ Exchange Rate API: Fonctionnelle (EUR: 0.9123)
🎉 Configuration suffisante pour démarrer le système!
```

## 🔒 Sécurité

- ❌ **Ne jamais** commiter le fichier `.env` dans Git
- ✅ Le fichier `.env` est dans `.gitignore`
- ✅ Utiliser `.env.example` pour la documentation
- 🔄 Régénérer les clés si compromises

## 🚨 Dépannage

### Erreur: "FRED API key not set"
```bash
# Vérifier que la clé est dans .env
grep FRED_API_KEY .env

# Vérifier que le fichier .env est chargé
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('FRED_API_KEY'))"
```

### Erreur: "Failed to fetch"
1. Vérifier la connectivité internet
2. Tester avec `python check_api_keys.py`
3. Vérifier les quotas API

### Performance lente
- Les APIs FRED peuvent être lentes (5-10 secondes)
- Le système utilise un cache intelligent
- Première requête plus lente, suivantes rapides

## 📊 Coûts Estimés

| Service | Coût/Mois | Usage Typique |
|---------|------------|---------------|
| FRED API | **GRATUIT** | Illimité |
| Serper API | **GRATUIT** | 2,500 recherches |
| DeepSeek API | ~$10-20 | 100 articles |
| HuggingFace | **GRATUIT** | Illimité |

**Total mensuel estimé: $10-20** pour 100 articles complets avec SEO optimisé.

## 🎯 Prêt à Démarrer

Une fois configuré, lancez l'API:

```bash
python api_crewai_generator.py
```

Puis testez sur http://127.0.0.1:5001/swagger/

🎉 **Félicitations ! Votre système de génération d'articles est opérationnel !**
