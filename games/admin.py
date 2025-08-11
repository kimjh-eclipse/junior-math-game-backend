from django.contrib import admin
from .models import GameResult


@admin.register(GameResult)
class GameResultAdmin(admin.ModelAdmin):
    list_display = ('user', 'problem_text', 'user_answer', 'correct_answer', 'is_correct', 'time_taken', 'created_at')
    list_filter = ('is_correct', 'created_at')
    search_fields = ('user__email', 'user__display_name', 'problem_text')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)