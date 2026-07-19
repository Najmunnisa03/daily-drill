from django.contrib import admin
from .models import TestDocument, StudentTestAttempt

@admin.register(TestDocument)
class TestDocumentAdmin(admin.ModelAdmin):
    list_display = ('topic', 'created_by', 'created_at')
    search_fields = ('topic',)
    readonly_fields = ('created_at',)

@admin.register(StudentTestAttempt)
class StudentTestAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'test', 'score', 'completed_at')
    list_filter = ('test', 'completed_at')
    search_fields = ('student__username', 'test__topic')
    readonly_fields = ('completed_at',)
