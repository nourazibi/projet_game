from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from games import views as game_views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentification
    path('accounts/', include('django.contrib.auth.urls')),
    path('accounts/register/', game_views.register, name='register'),

    # Déconnexion (avec redirection automatique)
     path('logout/', auth_views.LogoutView.as_view(next_page='/accounts/login/'), name='logout'),

    # Pages principales
    path('', game_views.game_list, name='game_list'),
    path('create/', game_views.create_game, name='create_game'),
    path('game/<slug:slug>/', game_views.game_detail, name='game_detail'),
    path('dashboard/', game_views.dashboard, name='dashboard'),
    path('game/<slug:slug>/toggle/', game_views.toggle_visibility, name='toggle_visibility'),
    path('game/<slug:slug>/delete/', game_views.delete_game, name='delete_game'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)