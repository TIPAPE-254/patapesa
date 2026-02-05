from django.contrib import admin
from .models import VideoTask, VideoTaskCompletion, TriviaBooklet, BookletQuestion, UserBooklet, UserAnswer


@admin.register(VideoTask)
class VideoTaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'reward_points', 'min_watch_seconds', 'daily_limit', 'active', 'created_at']
    list_filter = ['active', 'created_at']
    search_fields = ['title', 'youtube_url']
    list_editable = ['active']


@admin.register(VideoTaskCompletion)
class VideoTaskCompletionAdmin(admin.ModelAdmin):
    list_display = ['user', 'video', 'watch_duration', 'reward_earned', 'completed_at']
    list_filter = ['completed_at']
    search_fields = ['user__phone_number', 'video__title']
    readonly_fields = ['completed_at']


@admin.register(TriviaBooklet)
class TriviaBookletAdmin(admin.ModelAdmin):
    list_display = ['name', 'total_reward', 'get_question_count', 'active', 'created_at']
    list_filter = ['active', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['active']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Booklet Info', {
            'fields': ('name', 'description', 'active')
        }),
        ('Reward', {
            'fields': ('total_reward',),
            'description': 'Maximum reward is KES 20.00'
        }),
        ('Meta', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(BookletQuestion)
class BookletQuestionAdmin(admin.ModelAdmin):
    list_display = ['booklet', 'order', 'question_preview', 'correct_answer', 'created_at']
    list_filter = ['booklet', 'created_at']
    search_fields = ['booklet__name', 'question']
    ordering = ['booklet', 'order']
    fieldsets = (
        ('Question', {
            'fields': ('booklet', 'order', 'question')
        }),
        ('Options', {
            'fields': ('option_a', 'option_b', 'option_c', 'correct_answer')
        }),
        ('Meta', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def question_preview(self, obj):
        return obj.question[:60]
    question_preview.short_description = 'Question'


@admin.register(UserBooklet)
class UserBookletAdmin(admin.ModelAdmin):
    list_display = ['user', 'booklet', 'date', 'failed', 'finished', 'exited', 'reward_credited']
    list_filter = ['date', 'finished', 'exited', 'reward_credited']
    search_fields = ['user__phone_number', 'booklet__name']
    readonly_fields = ['created_at', 'date']
    
    fieldsets = (
        ('User & Booklet', {
            'fields': ('user', 'booklet', 'date')
        }),
        ('Progress', {
            'fields': ('failed', 'finished', 'exited', 'reward_credited')
        }),
        ('Meta', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ['user_booklet', 'question', 'answer', 'is_correct', 'created_at']
    list_filter = ['is_correct', 'created_at']
    search_fields = ['user_booklet__user__phone_number', 'question__question']
    readonly_fields = ['created_at']
    
    def user_booklet(self, obj):
        return f"{obj.user_booklet.user.phone_number} - {obj.user_booklet.booklet.name}"
    user_booklet.short_description = 'User Booklet'
