from django.core.management.base import BaseCommand

from config.demo import demo_user
from qa.models import Answer, Question, Tag, Vote

QUESTIONS = [
    ("Django'da migratsiya nima va qachon kerak?", ["django", "python"], 34,
     "Modelga yangi maydon qo'shdim, endi nima qilishim kerak?",
     [("makemigrations, keyin migrate buyrug'ini ishlating.", True)]),
    ("Serializer va ModelSerializer farqi nimada?", ["drf", "django"], 21,
     "Qachon qaysi birini tanlash kerak?",
     [("ModelSerializer maydonlarni modeldan o'zi oladi.", False)]),
    ("JWT tokenning muddati tugasa nima bo'ladi?", ["drf", "jwt"], 15,
     "Foydalanuvchi qayta login qilishi shartmi?",
     [("Refresh token bilan yangi access token olinadi.", True)]),
    ("SQL'da LEFT JOIN qachon ishlatiladi?", ["sql"], 9,
     "INNER JOIN bilan farqini misolda tushuntiring.", []),
    ("Python'da ro'yxatni teskari aylantirish usullari", ["python"], 27,
     "reverse() va [::-1] farqi bormi?",
     [("reverse() joyida o'zgartiradi, [::-1] yangi ro'yxat qaytaradi.", False)]),
]


class Command(BaseCommand):
    help = "Namunaviy savollar, javoblar va foydalanuvchilarni yaratadi"

    def handle(self, *args, **options):
        moderator = demo_user("moderator", "moderator")
        member = demo_user("azo", "member")
        for title, tags, views, body, answers in QUESTIONS:
            question, created = Question.objects.get_or_create(
                title=title, defaults={"author": member, "body": body, "views": views}
            )
            if not created:
                continue
            question.tags.set([Tag.objects.get_or_create(name=name)[0] for name in tags])
            for text, accepted in answers:
                answer = Answer.objects.create(question=question, author=moderator, body=text, is_accepted=accepted)
                Vote.objects.create(answer=answer, user=member, value=1)
        self.stdout.write(self.style.SUCCESS("Namunaviy ma'lumotlar tayyor."))
