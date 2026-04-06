# forum/admin.py
from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Post

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Настройки отображения категорий в админке"""
    list_display = ('name', 'description', 'created_at', 'topics_count')
    search_fields = ('name', 'description')
    ordering = ('name',)

    def topics_count(self, obj):
        """Показать количество тем в категории"""
        return obj.topics.count()
    topics_count.short_description = "Тем"

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Настройки отображения постов в админке"""
    list_display = (
        'title_preview',
        'author',
        'category_or_parent',
        'created_at',
        'is_topic_badge'
    )
    list_filter = ('category', 'created_at', 'parent')
    search_fields = ('title', 'content', 'author__username')
    readonly_fields = ('created_at', 'updated_at')  # Убрал 'depth'

    fieldsets = (
        ("Основное", {
            'fields': ('author', 'title', 'content')
        }),
        ("Классификация", {
            'fields': ('category', 'parent'),
            'description': '⚠️ Для ТЕМЫ: заполните category, оставьте parent пустым\n'
                          '✅ Для ОТВЕТА: выберите parent, category оставьте пустым'
        }),
        ("Служебное", {
            'fields': ('created_at', 'updated_at'),  # Убрал 'depth'
            'classes': ('collapse',)  # Скрытый блок по умолчанию
        }),
    )

    def title_preview(self, obj):
        """Короткий заголовок или начало текста"""
        if obj.is_topic:
            return format_html('🌳 {}', obj.title[:50])
        return obj.content[:50] + "..."
    title_preview.short_description = "Заголовок / Текст"

    def category_or_parent(self, obj):
        """Показать категорию (для тем) или родителя (для ответов)"""
        if obj.is_topic and obj.category:
            return f"📁 {obj.category.name}"
        if obj.parent:
            return f"🔁 Ответ на: {obj.parent.title_preview()}"
        return "—"
    category_or_parent.short_description = "Раздел"

    def is_topic_badge(self, obj):
        """Визуальный бейдж: тема или ответ"""
        if obj.is_topic:
            return format_html('🌳 ТЕМА')
        return format_html('🔁 ответ')
    is_topic_badge.short_description = "Тип"

    def get_queryset(self, request):
        """Оптимизация: подгружаем связанные данные одним запросом"""
        return super().get_queryset(request).select_related(
            'author', 'category', 'parent'
        )