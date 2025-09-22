import os
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
from PIL import Image
import io

# Charger les variables d'environnement
load_dotenv()

# Récupérer le token Hugging Face
HF_TOKEN = os.getenv('HF_TOKEN')
if not HF_TOKEN:
    print("❌ Erreur: Aucun token Hugging Face trouvé dans le fichier .env")
    exit(1)

print("🔑 Token Hugging Face trouvé")

# Initialiser le client
try:
    print("🔄 Initialisation du client Hugging Face...")
    client = InferenceClient(
        provider="black-forest-labs",
        api_key=HF_TOKEN
    )
    print("✅ Client initialisé avec succès")
    
    # Le prompt de génération d'image
    prompt = '''Create a professional infographic showing Bodycare store closure statistics: 
    444 job losses visualized as icons, UK map with store locations marked, 
    timeline of closure process over 60 days, economic impact metrics with charts 
    comparing retail sector trends. Use corporate blue and red colors with clean, 
    modern design suitable for business news content.'''

    print("🔄 Génération de l'image en cours...")
    print(f"📝 Prompt: {prompt[:100]}...")  # Afficher un aperçu du prompt
    
    # Générer l'image
    image = client.text_to_image(
        prompt=prompt,
        model="black-forest-labs/FLUX.1-dev"
    )
    
    # Sauvegarder l'image
    output_path = "test_generation.png"
    image.save(output_path)
    print(f"✅ Image générée avec succès et sauvegardée sous: {output_path}")
    
    # Afficher un message de succès
    print("\n🎉 La génération d'image a réussi !")
    
except Exception as e:
    print(f"❌ Erreur: {str(e)}")
    import traceback
    traceback.print_exc()
