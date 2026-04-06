# forum/urls.py
from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views

app_name = 'forum'  # Пространство имён для reverse-поиска URL

urlpatterns = [
    # === Основные страницы ===
    path('', views.index, name='index'),

    # Категория: список тем
    path('category/<int:category_id>/',
         views.category_detail,
         name='category_detail'),

    # Тема: пост + дерево ответов
    path('topic/<int:post_id>/',
         views.topic_detail,
         name='topic_detail'),

    # Создание темы в категории
    path('category/<int:category_id>/new/',
         views.create_topic,
         name='create_topic'),

    # Ответ на конкретный пост (для дерева)
    path('post/<int:parent_id>/reply/',
         views.reply_to_post,
         name='reply_to_post'),

    # === Авторизация (встроенные view Django) ===
    path('login/',
         LoginView.as_view(template_name='registration/login.html'),
         name='login'),

    path('logout/',
         LogoutView.as_view(next_page='forum:index'),
         name='logout'),

    # === Регистрация ===
    path('register/', views.register, name='register'),
]