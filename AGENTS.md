# AGENTS — AllThingsSimulator Backend

Документація для людей і AI-агентів, які працюють у цьому репозиторії.
Спочатку прочитай «Контракт» і «Що не можна ламати», потім — решту.

Бекенд обслуговує фронт з окремого репозиторію
`AllThingsSimulator_Frontend`. Задача бекенду — віддати каталог інструментів
і радіостанцій рівно в тому JSON, який фронт уже читає. Нічого з фронту сюди
не переносити.

---

## Стек і запуск

Python 3.12, Django 5.2 LTS, DRF, drf-spectacular. Прод — Render
(`render.yaml`), Gunicorn.

**Бази даних немає.** Ні ORM, ні міграцій, ні `db.sqlite3`, ні адмінки.
`DATABASES = {}`, `django.contrib.*` не підключені. Дані — JSON у
`apps/tools/data/tools.json` і `apps/radio/data/radio.stations.json`.

```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt   # Windows
.venv\Scripts\python manage.py validate_catalog
.venv\Scripts\python manage.py runserver 4000
```

Порт локально — **4000**: саме його фронт прописує у `VITE_API_URL`.

---

## Контракт

Фронт (`src/lib/api.ts`, `src/lib/radioApi.ts`) робить:

```ts
fetch(`${API_BASE}/api/tools`)                 // -> Tool[], Array.isArray(data)
fetch(`${API_BASE}/api/tools/${slug}`)         // -> Tool
fetch(`${API_BASE}/api/radio/stations?search=`) // -> RadioStation[]
```

Поточні ендпоінти:

```
GET /api/tools                  -> Tool[]           (голий масив, без пагінації)
GET /api/tools/{slug}           -> Tool | 404
GET /api/radio/stations         -> RadioStation[]   (голий масив)
GET /api/radio/stations?search= -> RadioStation[]
GET /api/radio/stations?genre=  -> RadioStation[]
GET /api/health                 -> {"ok": true}
```

### Tool

Рівно ці поля; набір закритий:

```json
{
  "slug": "geiger",
  "name": "Лічильник Гейгера",
  "category": "Симулятори",
  "description": "…",
  "meta": "18 CPM",
  "accent": "green",
  "icon": "radar",
  "status": "ready"
}
```

Закриті списки — у `apps/tools/enums.py` і `src/data/types.ts` (фронт).
Вони мусять збігатися символ у символ:

| Поле | Значення |
|---|---|
| `category` | `Щоденні інструменти`, `Симулятори`, `Експерименти`, `Випадкове` |
| `accent` | `red`, `blue`, `yellow`, `green` |
| `icon` | `ruler`, `radar`, `gauge`, `thermometer`, `compass`, `radio`, `coin`, `oscilloscope`, `crt`, `cellular`, `sand` |
| `status` | `ready`, `planned` |

Зараз у каталозі 8 інструментів, усі `ready`: `geiger`, `ruler`, `barometer`,
`thermo`, `compass`, `radio`, `coin`, `oscilloscope`.

`planned` — картка без кнопки «ВІДКРИТИ». Якщо сторінки ще немає,
`status` мусить бути `planned`.

### RadioStation

```json
{
  "id": "fip-jazz",
  "name": "FIP Jazz",
  "country": "Франція",
  "genre": "Джаз",
  "streamUrl": "https://icecast.radiofrance.fr/fipjazz-midfi.mp3"
}
```

- ключ саме `streamUrl` (camelCase), не `stream_url`;
- `favicon` опційний: якщо немає — ключа у відповіді немає;
- `genre` — відкритий набір: невідомий жанр → `[]`, а не 400;
- `id` унікальний, `streamUrl` — абсолютний http(s);
- аудіо бекенд не проксює, браузер грає напряму.

---

## Що не можна ламати

1. **Обгортка відповіді.** `/api/tools` і `/api/radio/stations` — голі масиви.
   Не `{"data": [...]}`, не `{"tools": [...]}`, не `{"count": 12, "results": [...]}`.
   Фронт перевіряє `Array.isArray(data)`; на обгортці він мовчки відкотиться
   на локальний каталог, і ви будете довго шукати, чому «бек не працює».
2. **Пагінація.** `DEFAULT_PAGINATION_CLASS = None`. Не вмикати глобально.
3. **Назви й набір полів.** Нове поле — лише після домовленості з фронтом
   (`src/data/types.ts`, `src/lib/radioApi.ts`). Внутрішні поля (`sort_order`)
   у JSON не віддаються: за це відповідають серіалізатори.
4. **Енуми.** Одна літера не та — картка не потрапить у фільтр або втратить
   іконку. Нове значення додається одночасно: бек + `src/components/Icon.tsx`
   (для іконок) + `src/data/types.ts`.
5. **Слеш на кінці.** Маршрути зроблені без обов'язкового слеша. Не замінювати
   на `DefaultRouter` зі слешем: зайвий 301 у ланцюжку fetch небажаний.
6. **CORS.** Без нього навіть правильний JSON не доїде. Дозволені origin-и —
   через env, а не хардкодом у в'юсі.
7. **Відсутність БД.** Не додавати `django.contrib.admin/auth/contenttypes`,
   не повертати `DATABASES` з engine, не створювати міграції. Це вимога
   проєкту, а не тимчасова заглушка.
8. **`UNAUTHENTICATED_USER = None` і лише `JSONRenderer`.** Без auth-застосунку
   інакше DRF лізе в `django.contrib.auth` і падає на старті.

---

## Архітектура (MVC)

Шари, зверху вниз — імпорти тільки в цей бік:

```
views.py         HTTP: розбір query-параметрів, статус, серіалізація
  services.py    бізнес-логіка; тут з'являться майбутні правила й кеш
    repositories.py  читання JSON і фільтрація
      models.py      доменні інваріанти (frozen dataclass)
```

- **Model** — `models.py` + `repositories.py` + `services.py`.
- **View** — `serializers.py`: форма JSON і валідація query.
- **Controller** — `views.py` + `urls.py`: маршрут і HTTP-відповідь.

Правила:

- Новий ендпоінт → новий метод у `views.py` (або окремий в'юх) + маршрут
  у `urls.py`. Читання файлів у в'юсі не робити — тільки через сервіс.
- Нова бізнес-логіка (фільтри, видимість, сортування) → `services.py`,
  доступ до даних → `repositories.py`.
- Нове поле моделі → датаклас + серіалізатор **тільки після** домовленості
  про контракт.
- Налаштування — у `config/settings/`: спільне в `base.py`, оточення в
  `dev.py`/`prod.py`. Секрети — тільки з env, не з коду.
- Загальні хелпери для читання JSON — `apps/common/datafiles.py`.

---

## Дані й тести

- Єдині джерела даних: `apps/tools/data/tools.json` (8 записів) і
  `apps/radio/data/radio.stations.json` (12 станцій).
- `python manage.py validate_catalog` перевіряє обидва файли; `--verbose`
  друкує кожен запис. Ця команда — обов'язковий крок білда на Render.
- Валідація відбувається і в рантаймі: битий JSON дає `ImproperlyConfigured`
  з номером запису й назвою поля, а не 500 без деталей.
- Перед комітом:

```bash
.venv\Scripts\python manage.py test      # 70 тестів
.venv\Scripts\ruff check .
.venv\Scripts\ruff format --check .
.venv\Scripts\python manage.py validate_catalog
curl http://localhost:4000/api/tools           # оком: масив, 8 елементів
curl http://localhost:4000/api/radio/stations  # оком: масив, 12 елементів
```

- Усі тести — `SimpleTestCase`: `TestCase` вимагав би БД, якої немає.
- Тести контракту (`apps/tools/tests/test_contract.py`,
  `apps/radio/tests/test_api.py`) — червоні, якщо JSON розійшовся з фронтом.
  Не «оновлювати очікування» без причини: спершу з'ясуй, що зміна справді
  узгоджена.
- `apps/common/tests/test_settings.py` стежить, щоб ніхто не повернув
  справжній бекенд БД, адмінку чи міграції.

---

## CORS і деплой

- `CORS_ALLOWED_ORIGINS` — список через кому; дефолт покриває `localhost:8443`
  і `:5173`.
- На Render прод-адресу фронту додають у дашборді (Blueprint: `sync: false`).
- `config.settings.prod` вимагає `DJANGO_SECRET_KEY`; `DEBUG=False`;
  `ALLOWED_HOSTS` бере `.onrender.com` + `RENDER_EXTERNAL_HOSTNAME`.
- HTTPS обов'язковий: фронт на https не смикне `http://` (mixed content).
  Health check виключений зі SSL-редіректу (`SECURE_REDIRECT_EXEMPT`).
- Білд: `pip install` + `validate_catalog`. `migrate`, `seed`, `collectstatic`
  не потрібні — не додавати їх назад.
- Render free засинає; перший запит може впасти в таймаут → фронт показує
  локальний каталог. Це нормально, не «зламаний бек».

---

## Гілки

Як у фронтовому репо:

```
main       — стабільна версія для показу
dev        — інтеграційна гілка
feature/*  — фіча від dev, PR у dev
hotfix/*   — від main
```

Коміт-меседжі описують, **що** змінилося («add radio stations endpoint»),
а не навіщо («chore: зробимо бекенд»).
