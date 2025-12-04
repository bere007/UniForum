from django.contrib import admin
from .models import Question, Answer, QuestionLike

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'created_at', 'likes_count')
    search_fields = ('title', 'body', 'author__username')
    list_filter = ('created_at',)
    ordering = ('-created_at',)

@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('id', 'question', 'author', 'created_at')
    search_fields = ('body', 'author__username')
    list_filter = ('created_at',)

@admin.register(QuestionLike)
class QuestionLikeAdmin(admin.ModelAdmin):
    list_display = ('id', 'question', 'user', 'created_at')
    list_filter = ('created_at',)
