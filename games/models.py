from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
import uuid

class GameProject(models.Model):
    VISIBILITY_CHOICES = [
        ("public", "Public"),
        ("private", "Privé"),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    genre = models.CharField(max_length=100)
    ambiance = models.CharField(max_length=100)
    keywords = models.TextField(blank=True)
    references = models.TextField(blank=True)
    world_description = models.TextField(blank=True)
    scenario = models.TextField(blank=True)
    characters = models.TextField(blank=True)
    character_image = models.ImageField(upload_to="game_images/", null=True, blank=True)
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default="private")
    created_at = models.DateTimeField(auto_now_add=True)
    summary = models.TextField(default="", blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.title}-{uuid.uuid4().hex[:6]}")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
