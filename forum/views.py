 forum/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate,logout
from django.db.models import Q
from .models import Category, Post
from .forms import RegisterForm, TopicForm, ReplyForm

# обработчики маршрутов

def index(request):
    """
    Главная страница: список всех категорий с количеством тем.
    GET-запрос, без обработки форм.
    """
    # Получаем все категории
    categories = Category.objects.all()
    
    # Для каждой категории считаем количество тем (оптимизация)
    for cat in categories:
        cat.topics_count = cat.topics.filter(parent__isnull=True).count()
    
    context = {
        'categories': categories,
        'page_title': 'Форум — Категории'
    }
    return render(request, 'forum/index.html', context)


def category_detail(request, category_id):
    """
    Страница категории: список тем (корневых постов).
    Показываем только посты, где parent=NULL (темы).
    """
    category = get_object_or_404(Category, id=category_id)
    
    # Получаем только темы этой категории (parent=NULL)
    topics = Post.objects.filter(
        category=category,
        parent__isnull=True  # Важно: только корневые посты
    ).select_related('author').order_by('-created_at')
    
    context = {
        'category': category,
        'topics': topics,
        'page_title': f'Категория: {category.name}'
    }
    return render(request, 'forum/category_detail.html', context)


def topic_detail(request, post_id):
    """
    Страница темы: отображаем тему + всё дерево ответов.
    
    post_id — это ID корневого поста (темы).
    Проверяем, что это действительно тема (parent=NULL).
    """
    # Получаем пост и проверяем, что это тема
    topic = get_object_or_404(Post, id=post_id, parent__isnull=True)
    
    # Получаем все ответы рекурсивно
    all_replies = topic.get_all_replies()
    
    # Форма для нового ответа на тему (не на конкретный ответ)
    if request.method == 'POST' and request.user.is_authenticated:
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.author = request.user
            reply.parent = topic  # Ответ на корневую тему
            reply.save()
            return redirect('forum:topic_detail', post_id=topic.id)
    else:
        form = ReplyForm()
    
    context = {
        'topic': topic,
        'replies': all_replies,
        'form': form,
        'page_title': topic.title
    }
    return render(request, 'forum/topic_detail.html', context)


def reply_to_post(request, parent_id):
    """
    Ответ на КОНКРЕТНЫЙ пост (не на тему).
    Создаёт новый пост с parent=parent_id.
    """
    parent = get_object_or_404(Post, id=parent_id)
    
    if request.method == 'POST' and request.user.is_authenticated:
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.author = request.user
            reply.parent = parent  # Ответ на указанный пост
            reply.save()
            # Возвращаемся к просмотру корневой темы
            root_topic = parent
            while root_topic.parent:
                root_topic = root_topic.parent
            return redirect('forum:topic_detail', post_id=root_topic.id)
    else:
        form = ReplyForm()
    
    context = {
        'parent': parent,
        'form': form,
        'page_title': f'Ответ на: {parent.title_preview}'
    }
    return render(request, 'forum/reply_form.html', context)


@login_required
def create_topic(request, category_id):
    """
    Создание новой темы в категории.
    Только для авторизованных пользователей (@login_required).
    """
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        form = TopicForm(request.POST)
        if form.is_valid():
            topic = form.save(commit=False)
            topic.author = request.user
            topic.parent = None  # Явно указываем, что это корень
            topic.category = category
            topic.save()
            return redirect('forum:topic_detail', post_id=topic.id)
    else:
        form = TopicForm(initial={'category': category})
    
    context = {
        'form': form,
        'category': category,
        'page_title': 'Новая тема'
    }
    return render(request, 'forum/create_topic.html', context)


def register(request):
    """
    Регистрация нового пользователя.
    После успешной регистрации — автоматический вход.
    """
    if request.user.is_authenticated:
        return redirect('forum:index')  # Уже вошёл — не показываем регистрацию
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Автоматическая авторизация после регистрации
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user_auth = authenticate(username=username, password=password)
            if user_auth:
                login(request, user_auth)
            return redirect('forum:index')
    else:
        form = RegisterForm()
    
    context = {
        'form': form,
        'page_title': 'Регистрация'
    }
    return render(request, 'registration/register.html', context)