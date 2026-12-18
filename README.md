# Savol-javob forumi

Dasturlash bo'yicha savol berish, javob yozish, javoblarga ovoz berish va eng yaxshi javobni tanlash tizimi.

**Jonli sayt:** https://drf-savol-javob.onrender.com

| Sahifa | Manzil |
| --- | --- |
| Bosh sahifa (SSR) | https://drf-savol-javob.onrender.com/ |
| Brauzerda yig'iladigan sahifa (CSR) | https://drf-savol-javob.onrender.com/csr/ |
| Swagger hujjati | https://drf-savol-javob.onrender.com/api/docs/ |
| Redoc hujjati | https://drf-savol-javob.onrender.com/api/redoc/ |
| API | https://drf-savol-javob.onrender.com/api/ |

> Sayt bepul hostingda turibdi. 15 daqiqa hech kim kirmasa uxlaydi, keyingi birinchi ochilish 1 daqiqagacha cho'ziladi. Uxlab turgach, saytda kiritilgan yangi ma'lumotlar o'chib, namunaviy holat tiklanadi.

## Texnologiyalar

Python 3.13, Django 5.2, Django REST Framework, SimpleJWT, django-filter, drf-spectacular, SQLite (PostgreSQL ham mumkin).

## Kompyuterda ishga tushirish (Windows)

Python 3.12 yoki undan yangisi o'rnatilgan bo'lishi kerak. Loyiha papkasida terminal oching:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

So'ng brauzerda http://127.0.0.1:8000/ manzilini oching.

Testlarni ishga tushirish:

```
python manage.py test
```

## Namunaviy foydalanuvchilar

`seed` buyrug'i quyidagilarni yaratadi. Hammasining paroli: `Demo#2026`

| Foydalanuvchi | Rol |
| --- | --- |
| `moderator` | Moderator |
| `azo` | A'zo |

## Ma'lumotlar bazasi

- Tag: teg (name)
- Question: savol (author, title, body, tags, image, views, is_closed)
- Answer: javob (question, author, body, is_accepted)
- Vote: ovoz (answer, user, value: +1 yoki -1)

## Loyiha qoidalari

- Sarlavha kamida 10 belgi, ko'pi bilan 5 ta teg, faqat mavjud teglar tanlanadi.
- Yopilgan savolga javob yozib bo'lmaydi, savolni moderator yopadi va ochadi.
- O'z javobingizga ovoz berib bo'lmaydi, bitta javobga bitta ovoz (fikrni o'zgartirish mumkin).
- Eng yaxshi javobni faqat savol muallifi tanlaydi, savolda bitta qabul qilingan javob bo'ladi (shartli UniqueConstraint).
- Savol yoki javobni muallifi o'zgartiradi, moderator istalganini o'chira oladi.
- Bir daqiqada ko'pi bilan 10 ta javob yozish mumkin (alohida throttle).
- Savol ochilganda ko'rishlar soni oshadi.

## API manzillari

| Metod | Manzil | Vazifasi | Kimga ruxsat |
| --- | --- | --- | --- |
| GET, POST | /api/questions/ | Savollar (filtr, qidiruv), savol berish (rasm bilan) | O'qish: hamma, yozish: a'zo |
| PATCH, DELETE | /api/questions/{id}/ | Savolni o'zgartirish, o'chirish | Muallif, moderator |
| POST | /api/questions/{id}/close/ | Savolni yopish yoki qayta ochish | Moderator |
| GET | /api/questions/{id}/export/ | Savol va javoblarni Markdown fayl qilib yuklab olish | Hamma |
| GET, POST | /api/answers/?question=1 | Javoblar, javob yozish | O'qish: hamma, yozish: a'zo |
| POST | /api/answers/{id}/vote/ | Javobga ovoz berish (+1 yoki -1) | Kirgan foydalanuvchi |
| POST | /api/answers/{id}/accept/ | Eng yaxshi javob deb belgilash | Savol muallifi |
| CRUD | /api/tags/ | Teglar | O'qish: hamma, yozish: moderator |

Hisob bilan ishlash:

| Metod | Manzil | Vazifasi |
| --- | --- | --- |
| POST | /api/auth/register/ | Ro'yxatdan o'tish |
| POST | /api/auth/login/ | Kirish, JWT olish (access, refresh) |
| POST | /api/auth/refresh/ | Access tokenni yangilash |
| POST | /api/auth/logout/ | Chiqish, refresh tokenni bekor qilish |
| POST | /api/auth/token/ | Oddiy Token olish |
| GET, PATCH | /api/auth/me/ | Mening profilim |
| POST | /api/auth/change-password/ | Parolni almashtirish |

Filtr, qidiruv va tartiblash namunalari: `?tag=django, ?unanswered=true, ?author=ali, ?is_closed=false, ?search=migratsiya, ?ordering=-views; javoblar: ?question=1, ?ordering=-score`

Sahifalash: `?page=2&page_size=20`

### Swagger'da sinab ko'rish

1. `/api/docs/` sahifasini oching.
2. `POST /api/auth/login/` ga namunaviy foydalanuvchi nomi va parolini yuboring.
3. Javobdagi `access` qiymatidan nusxa oling.
4. Yuqoridagi **Authorize** tugmasini bosib, `jwtAuth` maydoniga qo'ying.
5. Endi himoyalangan manzillarni ham sinash mumkin.

## Dizayn

Dasturchilar forumi uslubi: yuqorida to'q panel va yashil chiziq, monospace shriftli logotip va teglar. Savollar kartalar emas, qatorlar ro'yxati: chapda javoblar va ko'rishlar soni, o'ngda yon ustunda qoidalar.

Dizayn fayllari: `templates/base.html`, `templates/ssr.html`, `static/css/style.css`, `static/js/card.js`.

## Qaysi mavzu qayerda ishlatilgan

| Mavzu | Fayl |
| --- | --- |
| SSR va CSR | `config/pages.py`, `templates/ssr.html`, `static/js/csr.js` |
| Ma'lumotlar bazasini loyihalash, sozlamalar | `qa/models.py`, `config/settings.py` |
| Model, View, Serializer, Router | `qa/models.py`, `views.py`, `serializers.py`, `urls.py` |
| Session, Token, JWT | `users/views.py`, `users/urls.py`, `config/settings.py` |
| Ruxsatlar | `qa/permissions.py` |
| Filtrlash, qidiruv, tartiblash | `qa/filters.py`, `qa/views.py` |
| Pagination va throttling | `config/pagination.py`, `config/settings.py` |
| Statik fayllar, yuklash va yuklab olish | `config/files.py`, `config/storage.py`, `static/` |
| Testlash va hujjatlashtirish | `qa/tests.py`, `users/tests.py`, `/api/docs/` |
| API xavfsizligi | `config/settings.py`, `config/validators.py`, `config/storage.py` |
| Deploy | `build.sh`, `render.yaml`, `requirements.txt` |

## GitHub'ga yuklash

GitHub'da bo'sh repozitoriy oching, keyin loyiha papkasida:

```
git init
git add .
git commit -m "Birinchi versiya"
git branch -M main
git remote add origin https://github.com/FOYDALANUVCHI/REPO.git
git push -u origin main
```

`.env` va `db.sqlite3` fayllari yuklanmaydi, ular `.gitignore` ichida yozilgan.

## Loyihani topshirish

O'qituvchiga ikkita havola yuboriladi:

1. GitHub repozitoriyingiz manzili.
2. Jonli sayt manzili: https://drf-savol-javob.onrender.com

## Mustaqil ish

Loyihani o'zingizniki qilish uchun quyidagilardan kamida bittasini qo'shing:

- Reyting: har bir foydalanuvchining javoblariga berilgan ovozlar yig'indisini hisoblab, eng faol 10 kishini chiqarish.
- Savolning o'ziga ham ovoz berish imkonini qo'shish.
- Javobga izoh (comment) yozish va izohlarni javob ichida ko'rsatish.

> Jonli saytda faqat boshlang'ich versiya turadi. O'zingiz qo'shgan o'zgarishlar u yerda ko'rinmaydi. O'z versiyangizni chiqarish uchun render.com saytida New > Blueprint bo'limidan repozitoriyingizni tanlang, `render.yaml` fayli tayyor.
