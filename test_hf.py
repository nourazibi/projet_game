import os
import requests

# Récupère ta clé depuis les variables d'environnement
HF_KEY = os.getenv("HUGGINGFACE_API_KEY")
MODEL = "tiiuae/falcon-7b-instruct"  # ou le modèle que tu veux tester

headers = {"Authorization": f"Bearer {HF_KEY}"}

try:
    response = requests.get(f"https://api-inference.huggingface.co/models/{MODEL}", headers=headers)
    print("Status code:", response.status_code)
    print("Réponse :", response.text)
except Exception as e:
    print("Erreur :", e)
