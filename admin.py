from django.contrib import admin

from .models import Answer, Question, Tag, Vote

admin.site.register(Tag)
admin.site.register(Vote)


class AnswerInline(admin.StackedInline):
    model = Answer
    extra = 0


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "views", "is_closed", "created_at")
    list_filter = ("is_closed", "tags")
    search_fields = ("title", "body")
    inlines = [AnswerInline]
