import os
import requests
from django.conf import settings

BASE_URL = "https://api-inference.huggingface.co/models/"

HF_KEY = getattr(settings, "HUGGINGFACE_API_KEY", None) or os.getenv("HUGGINGFACE_API_KEY")

def _check_api_key():
    if not HF_KEY:
        raise ValueError("La clé Hugging Face n'est pas configurée !")

def generate_text(model, prompt, max_length=500):
    _check_api_key()
    headers = {"Authorization": f"Bearer {HF_KEY}"}
    payload = {"inputs": prompt, "parameters": {"max_new_tokens": max_length}}
    r = requests.post(BASE_URL + model, headers=headers, json=payload, timeout=60)
    r.raise_for_status()
    data = r.json()
    if isinstance(data, list):
        return data[0].get("generated_text", "")
    return str(data)

def generate_image(model, prompt):
    """Fonction pour générer des images via Hugging Face"""
    _check_api_key()
    headers = {"Authorization": f"Bearer {HF_KEY}"}
    payload = {"inputs": prompt}
    r = requests.post(BASE_URL + model, headers=headers, json=payload, timeout=120)
    r.raise_for_status()
    return r.content
