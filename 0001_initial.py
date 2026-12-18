import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

import config.validators


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Tag",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.SlugField(max_length=30, unique=True, verbose_name="Nomi")),
            ],
            options={"verbose_name": "Teg", "verbose_name_plural": "Teglar", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Question",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=200, verbose_name="Sarlavha")),
                ("body", models.TextField(verbose_name="Savol matni")),
                ("image", models.ImageField(blank=True, upload_to="questions/", validators=[config.validators.validate_file_size], verbose_name="Rasm (skrinshot)")),
                ("views", models.PositiveIntegerField(default=0, verbose_name="Ko'rishlar")),
                ("is_closed", models.BooleanField(default=False, verbose_name="Yopilgan")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan")),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="questions", to=settings.AUTH_USER_MODEL, verbose_name="Muallif")),
                ("tags", models.ManyToManyField(blank=True, related_name="questions", to="qa.tag", verbose_name="Teglar")),
            ],
            options={"verbose_name": "Savol", "verbose_name_plural": "Savollar", "ordering": ["-created_at", "-id"]},
        ),
        migrations.CreateModel(
            name="Answer",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("body", models.TextField(verbose_name="Javob matni")),
                ("is_accepted", models.BooleanField(default=False, verbose_name="Qabul qilingan")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Yozilgan")),
                ("question", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="answers", to="qa.question", verbose_name="Savol")),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="answers", to=settings.AUTH_USER_MODEL, verbose_name="Muallif")),
            ],
            options={
                "verbose_name": "Javob",
                "verbose_name_plural": "Javoblar",
                "ordering": ["-is_accepted", "created_at", "id"],
                "constraints": [models.UniqueConstraint(condition=models.Q(("is_accepted", True)), fields=("question",), name="one_accepted_answer")],
            },
        ),
        migrations.CreateModel(
            name="Vote",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("value", models.SmallIntegerField(choices=[(1, "Foydali"), (-1, "Foydasiz")], verbose_name="Ovoz")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Berilgan")),
                ("answer", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="votes", to="qa.answer", verbose_name="Javob")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="answer_votes", to=settings.AUTH_USER_MODEL, verbose_name="Foydalanuvchi")),
            ],
            options={
                "verbose_name": "Ovoz",
                "verbose_name_plural": "Ovozlar",
                "ordering": ["id"],
                "constraints": [models.UniqueConstraint(fields=("answer", "user"), name="one_vote_per_answer")],
            },
        ),
    ]
