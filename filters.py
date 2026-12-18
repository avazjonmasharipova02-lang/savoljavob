import django_filters as filters

from .models import Question


class QuestionFilter(filters.FilterSet):
    tag = filters.CharFilter(field_name="tags__name", label="Teg")
    author = filters.CharFilter(field_name="author__username", label="Muallif (username)")
    unanswered = filters.BooleanFilter(method="filter_unanswered", label="Javobsiz savollar")

    class Meta:
        model = Question
        fields = ["is_closed"]

    def filter_unanswered(self, queryset, name, value):
        return queryset.filter(answers_count=0) if value else queryset.filter(answers_count__gt=0)
