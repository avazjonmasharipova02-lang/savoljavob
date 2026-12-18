from rest_framework import serializers

from .models import Answer, Question, Tag, Vote

MAX_TAGS = 5


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]


class QuestionSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    tags = serializers.SlugRelatedField(
        slug_field="name", many=True, queryset=Tag.objects.all(), required=False
    )
    answers_count = serializers.IntegerField(read_only=True)
    has_accepted = serializers.BooleanField(read_only=True)

    class Meta:
        model = Question
        fields = [
            "id", "title", "body", "tags", "image", "author", "views", "is_closed",
            "answers_count", "has_accepted", "created_at",
        ]
        read_only_fields = ["views", "is_closed"]

    def validate_title(self, value):
        value = value.strip()
        if len(value) < 10:
            raise serializers.ValidationError("Sarlavha kamida 10 belgidan iborat bo'lsin.")
        return value

    def validate_tags(self, tags):
        if len(tags) > MAX_TAGS:
            raise serializers.ValidationError(f"Ko'pi bilan {MAX_TAGS} ta teg tanlang.")
        return tags


class AnswerSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    score = serializers.IntegerField(read_only=True)

    class Meta:
        model = Answer
        fields = ["id", "question", "body", "author", "is_accepted", "score", "created_at"]
        read_only_fields = ["is_accepted"]

    def validate_question(self, question):
        if self.instance and question != self.instance.question:
            raise serializers.ValidationError("Javobni boshqa savolga ko'chirib bo'lmaydi.")
        if question.is_closed:
            raise serializers.ValidationError("Savol yopilgan, javob yozib bo'lmaydi.")
        return question


class VoteSerializer(serializers.Serializer):
    value = serializers.ChoiceField(choices=Vote.Direction.choices, help_text="1 - foydali, -1 - foydasiz")
