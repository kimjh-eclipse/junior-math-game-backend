from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, GameSession


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'display_name', 'age', 'grade', 'total_games_played', 'total_score', 'is_active', 'date_joined')
    list_filter = ('is_active', 'is_staff', 'age', 'grade', 'date_joined')
    search_fields = ('email', 'display_name', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('개인정보', {'fields': ('first_name', 'last_name', 'display_name', 'age', 'grade', 'avatar')}),
        ('게임 통계', {'fields': ('total_games_played', 'total_score')}),
        ('권한', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('중요한 날짜', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2'),
        }),
    )


@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'game_type', 'score', 'difficulty', 'duration', 'completed', 'created_at')
    list_filter = ('game_type', 'difficulty', 'completed', 'created_at')
    search_fields = ('user__email', 'user__display_name', 'game_type')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)