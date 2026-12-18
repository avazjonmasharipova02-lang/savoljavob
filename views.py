from django.db import transaction
from django.db.models import F, Sum
from django.db.models.functions import Coalesce
from django.http import HttpResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from .filters import QuestionFilter
from .models import Answer, Question, Tag, Vote
from .permissions import IsAuthorOrModerator, IsModerator, IsModeratorOrReadOnly
from .serializers import AnswerSerializer, QuestionSerializer, TagSerializer, VoteSerializer


class AnswerRateThrottle(UserRateThrottle):
    """Javob yozish uchun alohida chegara: spamdan himoya."""

    scope = "answers"
    rate = "10/min"


def answers_with_score():
    return (
        Answer.objects.select_related("author", "question")
        .annotate(score=Coalesce(Sum("votes__value"), 0))
        .order_by("-is_accepted", "created_at", "id")
    )


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [IsModeratorOrReadOnly]
    search_fields = ["name"]


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.select_related("author").prefetch_related("tags").with_stats()
    serializer_class = QuestionSerializer
    permission_classes = [IsAuthorOrModerator]
    filterset_class = QuestionFilter
    search_fields = ["title", "body"]
    ordering_fields = ["created_at", "views", "answers_count"]

    def perform_create(self, serializer):
        self.save_question(serializer, author=self.request.user)

    def perform_update(self, serializer):
        self.save_question(serializer)

    def save_question(self, serializer, **extra):
        question = serializer.save(**extra)
        serializer.instance = self.get_queryset().get(pk=question.pk)

    def retrieve(self, request, *args, **kwargs):
        question = self.get_object()
        # F() bilan oshiramiz: bir vaqtda kelgan so'rovlar bir-birini o'chirib yubormaydi
        Question.objects.filter(pk=question.pk).update(views=F("views") + 1)
        question.views += 1
        return Response(self.get_serializer(question).data)

    @extend_schema(
        summary="Savolni yopish yoki qayta ochish",
        request=None,
        responses=inline_serializer("CloseState", {"id": serializers.IntegerField(), "is_closed": serializers.BooleanField()}),
    )
    @action(detail=True, methods=["post"], permission_classes=[IsModerator])
    def close(self, request, pk=None):
        question = self.get_object()
        question.is_closed = not question.is_closed
        question.save(update_fields=["is_closed"])
        return Response({"id": question.pk, "is_closed": question.is_closed})

    @extend_schema(summary="Savol va javoblarni Markdown fayl qilib yuklab olish", responses={200: OpenApiTypes.BINARY})
    @action(detail=True, methods=["get"])
    def export(self, request, pk=None):
        question = self.get_object()
        answers = list(answers_with_score().filter(question=question))
        lines = [
            f"# {question.title}", "", question.body, "",
            f"Muallif: {question.author.username}",
            f"Teglar: {', '.join(tag.name for tag in question.tags.all())}",
            "", f"## Javoblar ({len(answers)})",
        ]
        for answer in answers:
            mark = " - qabul qilingan" if answer.is_accepted else ""
            lines += ["", f"### {answer.author.username} (ball: {answer.score}){mark}", "", answer.body]
        response = HttpResponse("\n".join(lines), content_type="text/markdown; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="savol_{question.pk}.md"'
        return response


class AnswerViewSet(viewsets.ModelViewSet):
    serializer_class = AnswerSerializer
    permission_classes = [IsAuthorOrModerator]
    filterset_fields = ["question", "is_accepted"]
    search_fields = ["body"]
    ordering_fields = ["score", "created_at"]

    def get_queryset(self):
        return answers_with_score()

    def get_throttles(self):
        if self.action == "create":
            return [AnswerRateThrottle()]
        return super().get_throttles()

    def perform_create(self, serializer):
        self.save_answer(serializer, author=self.request.user)

    def perform_update(self, serializer):
        self.save_answer(serializer)

    def save_answer(self, serializer, **extra):
        answer = serializer.save(**extra)
        serializer.instance = self.get_queryset().get(pk=answer.pk)

    def fresh(self, answer):
        return Response(self.get_serializer(self.get_queryset().get(pk=answer.pk)).data)

    @extend_schema(summary="Javobga ovoz berish", request=VoteSerializer, responses=AnswerSerializer)
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def vote(self, request, pk=None):
        answer = self.get_object()
        if answer.author_id == request.user.id:
            raise ValidationError({"detail": "O'z javobingizga ovoz bera olmaysiz."})
        data = VoteSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        value = data.validated_data["value"]
        if Vote.objects.filter(answer=answer, user=request.user, value=value).exists():
            raise ValidationError({"detail": "Siz bu javobga shunday ovoz bergansiz."})
        Vote.objects.update_or_create(answer=answer, user=request.user, defaults={"value": value})
        return self.fresh(answer)

    @extend_schema(summary="Eng yaxshi javob deb belgilash", request=None, responses=AnswerSerializer)
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def accept(self, request, pk=None):
        answer = self.get_object()
        if answer.question.author_id != request.user.id:
            raise PermissionDenied("Javobni faqat savol muallifi qabul qiladi.")
        with transaction.atomic():
            # Avval eski tanlovni olib tashlaymiz, keyin yangisini belgilaymiz
            Answer.objects.filter(question=answer.question, is_accepted=True).update(is_accepted=False)
            Answer.objects.filter(pk=answer.pk).update(is_accepted=True)
        return self.fresh(answer)
