from django.conf import settings
from django.db import models
from django.db.models import Count, Exists, OuterRef, Q

from config.validators import validate_file_size


class Tag(models.Model):
    name = models.SlugField("Nomi", max_length=30, unique=True)

    class Meta:
        verbose_name = "Teg"
        verbose_name_plural = "Teglar"
        ordering = ["name"]

    def __str__(self):
        return self.name


class QuestionQuerySet(models.QuerySet):
    def with_stats(self):
        """Javoblar soni (answers_count) va qabul qilingan javob borligini (has_accepted) qo'shadi."""
        accepted = Answer.objects.filter(question=OuterRef("pk"), is_accepted=True)
        # Count ishlatilganda Meta.ordering hisobga olinmaydi, tartibni ochiq yozamiz
        return self.annotate(answers_count=Count("answers"), has_accepted=Exists(accepted)).order_by(
            "-created_at", "-id"
        )


class Question(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="questions",
        verbose_name="Muallif",
    )
    title = models.CharField("Sarlavha", max_length=200)
    body = models.TextField("Savol matni")
    tags = models.ManyToManyField(Tag, related_name="questions", blank=True, verbose_name="Teglar")
    image = models.ImageField(
        "Rasm (skrinshot)", upload_to="questions/", blank=True, validators=[validate_file_size]
    )
    views = models.PositiveIntegerField("Ko'rishlar", default=0)
    is_closed = models.BooleanField("Yopilgan", default=False)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)

    objects = QuestionQuerySet.as_manager()

    class Meta:
        verbose_name = "Savol"
        verbose_name_plural = "Savollar"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title


class Answer(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="answers", verbose_name="Savol"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="answers",
        verbose_name="Muallif",
    )
    body = models.TextField("Javob matni")
    is_accepted = models.BooleanField("Qabul qilingan", default=False)
    created_at = models.DateTimeField("Yozilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Javob"
        verbose_name_plural = "Javoblar"
        ordering = ["-is_accepted", "created_at", "id"]
        # Har bir savolda faqat bitta qabul qilingan javob bo'lishi mumkin
        constraints = [
            models.UniqueConstraint(
                fields=["question"], condition=Q(is_accepted=True), name="one_accepted_answer"
            ),
        ]

    def __str__(self):
        return self.body[:40]


class Vote(models.Model):
    class Direction(models.IntegerChoices):
        UP = 1, "Foydali"
        DOWN = -1, "Foydasiz"

    answer = models.ForeignKey(
        Answer, on_delete=models.CASCADE, related_name="votes", verbose_name="Javob"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="answer_votes",
        verbose_name="Foydalanuvchi",
    )
    value = models.SmallIntegerField("Ovoz", choices=Direction.choices)
    created_at = models.DateTimeField("Berilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Ovoz"
        verbose_name_plural = "Ovozlar"
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["answer", "user"], name="one_vote_per_answer"),
        ]

    def __str__(self):
        return f"{self.user}: {self.value}"
