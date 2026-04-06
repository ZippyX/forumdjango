# forum/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Category, Post

class RegisterForm(UserCreationForm):
    """
    Форма регистрации нового пользователя.
    Наследуется от встроенной UserCreationForm,
    добавляем только поле email.
    """
    email = forms.EmailField(
        required=True,
        label="Email",
        help_text="Введите ваш email для восстановления пароля"
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        """Переопределяем сохранение: добавляем email"""
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user

class TopicForm(forms.ModelForm):
    """
    Форма создания НОВОЙ ТЕМЫ.
    Показывает только поля для темы: категория, заголовок, текст.
    """
    class Meta:
        model = Post
        fields = ['category', 'title', 'content']
        widgets = {
            'category': forms.Select(attrs={
                'class': 'form-control',
                'required': 'required'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Кратко и понятно о чём тема',
                'maxlength': '200',
                'required': 'required'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Опишите ваш вопрос или идею подробно...',
                'required': 'required'
            }),
        }

    def __init__(self, *args, **kwargs):
        """Инициализация: скрываем поле parent, оно не нужно для тем"""
        super().__init__(*args, **kwargs)
        # Убираем parent из формы (тема не может иметь родителя)
        if 'parent' in self.fields:
            del self.fields['parent']
        # category обязательно для темы
        self.fields['category'].empty_label = "Выберите категорию..."

class ReplyForm(forms.ModelForm):
    """
    Форма ОТВЕТА на пост.
    Показывает только поле с текстом.
    Родительский пост и автор заполняются во view.
    """
    class Meta:
        model = Post
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Напишите ваш ответ...',
                'required': 'required'
            }),
        }

    def __init__(self, *args, **kwargs):
        """Убираем лишние поля: ответ не имеет заголовка и категории"""
        super().__init__(*args, **kwargs)
        for field_name in ['category', 'parent', 'title']:
            if field_name in self.fields:
                del self.fields[field_name]