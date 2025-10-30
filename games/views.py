from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.conf import settings
from django.core.files.base import ContentFile

from .forms import GameForm
from .models import GameProject

# SDK OpenAI ou Groq
from openai import OpenAI
import base64

client = OpenAI(api_key=settings.OPENAI_API_KEY)

# --- Mode démo ---
DEMO_MODE = False
DEMO_CHARACTERS = [
    {"name": "Héros courageux", "role": "Protagoniste", "abilities": "Force, Courage"},
    {"name": "Mage mystérieux", "role": "Support", "abilities": "Magie, Sagesse"},
    {"name": "Ennemi redoutable", "role": "Antagoniste", "abilities": "Ruse, Puissance"},
]

@login_required
def create_game(request):
    project = None
    characters_list = []

    if request.method == "POST":
        form = GameForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data

            if DEMO_MODE:
                world = f"[DEMO] Univers pour {data['title']} : un monde rempli de mystères."
                scenario = "[DEMO] Scénario : 3 actes avec rebondissements."
                characters = "[DEMO] Personnages :\n1. Héros courageux\n2. Mage mystérieux\n3. Ennemi redoutable"
                characters_list = DEMO_CHARACTERS
                img_url = "/static/demo_image.png"
            else:
                prompt = f"""
                Crée un univers de jeu pour le titre "{data['title']}" avec :
                - Une description du monde
                - Un scénario principal
                - Trois personnages principaux avec leur rôle et capacités.
                Format :
                World: <description>
                Scenario: <texte>
                Characters:
                <Nom>: <Rôle>, <Capacités>
                """

                try:
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "Tu es un générateur d’univers de jeu de rôle."},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.8,
                        max_tokens=800,
                    )
                    ai_text = response.choices[0].message.content.strip()

                    # Parsing simple
                    if "Scenario:" in ai_text and "Characters:" in ai_text:
                        world = ai_text.split("Scenario:")[0].replace("World:", "").strip()
                        scenario = ai_text.split("Scenario:")[1].split("Characters:")[0].strip()
                        characters_text = ai_text.split("Characters:")[1].strip()

                        characters_list = []
                        for line in characters_text.split("\n"):
                            if ":" in line and "," in line:
                                name, rest = line.split(":", 1)
                                role, abilities = rest.split(",", 1)
                                characters_list.append({
                                    "name": name.strip(),
                                    "role": role.strip(),
                                    "abilities": abilities.strip()
                                })
                        characters = characters_text
                    else:
                        world, scenario, characters = ai_text, "", ""
                        characters_list = []

                    # Génération image IA (optionnelle)
                    image_response = client.images.generate(
                        model="mixtral-image-1",
                        prompt=f"Illustration pour le jeu '{data['title']}' ambiance {data['ambiance']}",
                        size="1024x1024"
                    )
                    image_data = base64.b64decode(image_response.data[0].b64_json)

                except Exception as e:
                    world = f"Erreur IA : {e}"
                    scenario = ""
                    characters = ""
                    characters_list = []
                    image_data = None

            # Création projet
            project = GameProject.objects.create(
                title=data["title"],
                owner=request.user,
                genre=data["genre"],
                ambiance=data["ambiance"],
                keywords=data.get("keywords", ""),
                references=data.get("references", ""),
                world_description=world,
                scenario=scenario,
                characters=characters,
                
            )

            # Sauvegarde image
            if not DEMO_MODE and image_data:
                project.character_image.save(f"{project.slug}.png", ContentFile(image_data))
                project.save()

            return redirect("game_detail", slug=project.slug)
    else:
        form = GameForm()

    return render(request, "games/create_game.html", {
        "form": form,
        "project": project,
        "characters_list": characters_list,
    })

def game_list(request):
    projects = GameProject.objects.filter(visibility="public")
    return render(request, "games/game_list.html", {"projects": projects})

def game_detail(request, slug):
    project = get_object_or_404(GameProject, slug=slug)
    characters_list = []
    if "[DEMO]" in project.characters:
        characters_list = DEMO_CHARACTERS
    return render(request, "games/game_detail.html", {
        "project": project,
        "characters_list": characters_list,
    })

@login_required
def dashboard(request):
    projects = GameProject.objects.filter(owner=request.user).order_by('-created_at')
    return render(request, "games/dashboard.html", {"projects": projects})

@login_required
def toggle_visibility(request, slug):
    project = get_object_or_404(GameProject, slug=slug, owner=request.user)
    project.visibility = "public" if project.visibility == "private" else "private"
    project.save()
    return redirect("dashboard")

@login_required
def delete_game(request, slug):
    project = get_object_or_404(GameProject, slug=slug, owner=request.user)
    project.delete()
    return redirect("dashboard")

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("game_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})
