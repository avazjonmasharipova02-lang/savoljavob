from io import BytesIO

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APITestCase

from users.models import User

from .models import Answer, Question, Tag


class ForumTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.ali = User.objects.create_user("ali", "ali@test.uz", "x")
        self.vali = User.objects.create_user("vali", "vali@test.uz", "x")
        self.moderator = User.objects.create_user("lola", "lola@test.uz", "x", role="moderator")
        for name in ["python", "django", "sql"]:
            Tag.objects.create(name=name)
        self.question = Question.objects.create(
            author=self.ali, title="Django'da migratsiya qanday ishlaydi?", body="Tushuntirib bering."
        )
        self.question.tags.set(Tag.objects.filter(name="python"))
        self.answer = Answer.objects.create(question=self.question, author=self.vali, body="makemigrations ishlating.")

    def ask(self, **extra):
        data = {"title": "Serializer nima uchun kerak?", "body": "Misol bilan.", "tags": ["python", "django"], **extra}
        return self.client.post("/api/questions/", data, format="json")

    def test_member_asks_question(self):
        self.assertEqual(self.ask().status_code, 401)
        self.client.force_authenticate(self.ali)
        response = self.ask()
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual((response.data["tags"], response.data["author"]), (["django", "python"], "ali"))
        self.assertEqual((response.data["answers_count"], response.data["has_accepted"]), (0, False))
        for name in ["js", "go", "css"]:
            Tag.objects.create(name=name)
        for extra in [{"title": "Nima?"}, {"tags": ["python", "django", "sql", "js", "go", "css"]}, {"tags": ["rust"]}]:
            with self.subTest(extra=extra):
                self.assertEqual(self.ask(**extra).status_code, 400)

    def test_question_with_image(self):
        buffer = BytesIO()
        Image.new("RGB", (10, 10), "gray").save(buffer, "PNG")
        image = SimpleUploadedFile("xato.png", buffer.getvalue(), content_type="image/png")
        data = {"title": "Bu xato nimani bildiradi?", "body": "Skrinshot ilova qildim.", "tags": ["python"], "image": image}
        self.client.force_authenticate(self.vali)
        response = self.client.post("/api/questions/", data, format="multipart")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertIn("/media/questions/", response.data["image"])
        self.assertEqual(response.data["tags"], ["python"])

    def test_moderator_role_is_not_open(self):
        data = {"username": "xaker", "email": "x@test.uz", "password": "Murakkab#2026", "role": "moderator"}
        self.assertEqual(self.client.post("/api/auth/register/", data).status_code, 400)

    def test_closed_question_rejects_answers(self):
        close = f"/api/questions/{self.question.pk}/close/"
        answer = {"question": self.question.pk, "body": "Yana bir javob"}
        self.client.force_authenticate(self.ali)
        self.assertEqual(self.client.post(close).status_code, 403)
        self.client.force_authenticate(self.moderator)
        self.assertTrue(self.client.post(close).data["is_closed"])
        self.client.force_authenticate(self.vali)
        self.assertEqual(self.client.post("/api/answers/", answer).status_code, 400)
        self.client.force_authenticate(self.moderator)
        self.assertFalse(self.client.post(close).data["is_closed"])
        self.client.force_authenticate(self.vali)
        self.assertEqual(self.client.post("/api/answers/", answer).status_code, 201)

    def test_vote_rules(self):
        url = f"/api/answers/{self.answer.pk}/vote/"
        self.assertEqual(self.client.post(url, {"value": 1}).status_code, 401)
        self.client.force_authenticate(self.vali)
        self.assertEqual(self.client.post(url, {"value": 1}).status_code, 400)
        self.client.force_authenticate(self.ali)
        self.assertEqual(self.client.post(url, {"value": 1}).data["score"], 1)
        self.assertEqual(self.client.post(url, {"value": 1}).status_code, 400)
        self.assertEqual(self.client.post(url, {"value": -1}).data["score"], -1)
        self.assertEqual(self.client.post(url, {"value": 2}).status_code, 400)
        self.client.force_authenticate(self.moderator)
        self.assertEqual(self.client.post(url, {"value": -1}).data["score"], -2)

    def test_accept_answer(self):
        second = Answer.objects.create(question=self.question, author=self.moderator, body="Boshqa usul")
        self.client.force_authenticate(self.vali)
        self.assertEqual(self.client.post(f"/api/answers/{self.answer.pk}/accept/").status_code, 403)
        self.client.force_authenticate(self.ali)
        self.assertTrue(self.client.post(f"/api/answers/{self.answer.pk}/accept/").data["is_accepted"])
        self.assertTrue(self.client.post(f"/api/answers/{second.pk}/accept/").data["is_accepted"])
        self.answer.refresh_from_db()
        self.assertFalse(self.answer.is_accepted)
        self.assertTrue(self.client.get("/api/questions/").data["results"][0]["has_accepted"])
        first = self.client.get("/api/answers/", {"question": self.question.pk}).data["results"][0]
        self.assertEqual(first["id"], second.pk)  # qabul qilingan javob birinchi turadi

    def test_edit_and_delete_permissions(self):
        url = f"/api/questions/{self.question.pk}/"
        self.client.force_authenticate(self.vali)
        self.assertEqual(self.client.patch(url, {"body": "O'zgardi"}).status_code, 403)
        self.client.force_authenticate(self.ali)
        self.assertEqual(self.client.patch(url, {"body": "Aniqroq yozdim"}).status_code, 200)
        self.client.force_authenticate(self.moderator)
        self.assertEqual(self.client.delete(f"/api/answers/{self.answer.pk}/").status_code, 204)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_views_counter(self):
        url = f"/api/questions/{self.question.pk}/"
        self.client.get(url)
        self.assertEqual(self.client.get(url).data["views"], 2)

    def test_filters_search_ordering(self):
        other = Question.objects.create(author=self.vali, title="SQL JOIN turlari qaysilar?", body="INNER va LEFT")
        other.tags.set(Tag.objects.filter(name="sql"))
        Question.objects.filter(pk=other.pk).update(views=50)
        url = "/api/questions/"
        self.assertEqual(self.client.get(url, {"unanswered": "true"}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"tag": "python"}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"author": "vali"}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"search": "migratsiya"}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"ordering": "-views"}).data["results"][0]["id"], other.pk)
        self.assertEqual(self.client.get(url, {"ordering": "-answers_count"}).data["results"][0]["id"], self.question.pk)

    def test_export_markdown(self):
        Answer.objects.filter(pk=self.answer.pk).update(is_accepted=True)
        response = self.client.get(f"/api/questions/{self.question.pk}/export/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response["Content-Disposition"])
        text = response.content.decode()
        self.assertIn("# Django'da migratsiya qanday ishlaydi?", text)
        self.assertIn("### vali (ball: 0) - qabul qilingan", text)

    def test_answer_throttling(self):
        self.client.force_authenticate(self.vali)
        codes = [
            self.client.post("/api/answers/", {"question": self.question.pk, "body": f"Javob {n}"}).status_code
            for n in range(11)
        ]
        self.assertEqual(codes, [201] * 10 + [429])

    def test_pagination(self):
        for number in range(10):
            Question.objects.create(author=self.ali, title=f"Savol raqami {number}", body="...")
        data = self.client.get("/api/questions/", {"page": 2}).data
        self.assertEqual((data["count"], len(data["results"])), (11, 1))
