# forum/models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Category(models.Model):
    """
    Категория форума (раздел)
    Пример: "Помощь", "Новости", "Флудилка"
    """
    name = models.CharField(
        "Название категории",
        max_length=100,
        unique=True  # Нельзя создать две категории с одинаковым именем
    )
    description = models.TextField(
        "Описание",
        blank=True,  # Поле необязательное
        help_text="Кратко о чём эта категория"
    )
    created_at = models.DateTimeField(
        "Дата создания",
        auto_now_add=True  # Заполняется автоматически при создании
    )
    
    def __str__(self):
        """Возвращает имя категории для отображения"""
        return self.name
    
    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['name']  # Сортировка по имени в админке


class Post(models.Model):
    """
    Универсальная модель для тем и ответов.
    Как отличить тему от ответа:
    • ТЕМА: parent=None, category=заполнено, title=заполнено
    • ОТВЕТ: parent=заполнено, category=None, title=""
    """
    # Связь с категорией (только для тем!)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        verbose_name="Категория",
        null=True,           # Разрешаем NULL для ответов
        blank=True,          # Не обязательно в формах
        related_name='topics'  # category.topics.all() - все темы категории
    )
    
    # Ссылка на родительский пост (для дерева ответов)
    parent = models.ForeignKey(
        'self',              # Ссылка на саму модель Post
        on_delete=models.CASCADE,
        verbose_name="Ответ на",
        null=True,           # NULL = это корневой пост (тема)
        blank=True,
        related_name='replies'  # post.replies.all() - все прямые ответы
    )
    
    # Автор сообщения
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="Автор",
        related_name='forum_posts'
    )
    
    # Заголовок (только для тем)
    title = models.CharField(
        "Заголовок темы",
        max_length=200,
        blank=True,  # Пустой для ответов
        help_text="Заполняется только для новых тем"
    )
    
    # Текст сообщения
    content = models.TextField(
        "Текст сообщения",
        help_text="Основное содержание поста"
    )
    
    # Даты
    created_at = models.DateTimeField(
        "Дата создания",
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        "Дата обновления",
        auto_now=True  # Меняется при каждом сохранении
    )
    
    def __str__(self):
        """Отображение в админке: заголовок или начало текста"""
        if self.is_topic:
            return f"🌳 Тема: {self.title}"
        return f"🔁 Ответ: {self.content[:50]}..."
    
    @property
    def is_topic(self):
        """
        Свойство: является ли этот пост темой (корнем дерева)
        Тема = нет родителя + есть категория
        """
        return self.parent is None and self.category is not None
    
    @property
    def depth(self):
        """
        Глубина вложенности (для отображения отступов)
        Тема = 0, прямой ответ = 1, ответ на ответ = 2, и т.д.
        """
        if self.parent is None:
            return 0
        return 1 + self.parent.depth  # Рекурсивный подсчёт
    
    def get_all_replies(self):
        """
        Получить ВСЕ вложенные ответы (рекурсивно)
        Используется для отображения всего дерева под темой
        """
        replies = list(self.replies.all())
        for reply in list(replies):  # Копия списка для безопасного изменения
            replies.extend(reply.get_all_replies())
        return replies
    
    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
        ordering = ['-created_at']  # Новые сверху
        indexes = [
            # Индексы для ускорения частых запросов
            models.Index(fields=['category', '-created_at']),  # Темы категории
            models.Index(fields=['parent', 'created_at']),     # Ответы поста
        ]