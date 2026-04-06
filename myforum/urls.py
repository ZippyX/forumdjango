# myforum/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Админ-панель Django
    path('admin/', admin.site.urls),

    # Все URL нашего приложения forum
    path('', include('forum.urls')),
]