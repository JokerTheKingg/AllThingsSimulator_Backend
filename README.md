# AllThingsSimulator — Backend

API каталогу мініінструментів і радіостанцій для фронтенду
[AllThingsSimulator_Frontend](../AllThingsSimulator_Frontend).
Окремий репозиторій, MVC-подібна структура:
в'юхи → серіалізатори → сервіси → репозиторій → модель.

Стек: **Python 3.12 + Django 5.2 LTS + Django REST Framework**.
**Бази даних немає** — ні SQLite, ні ORM, ні міграцій, ні адмінки.
Довідники лежать у JSON-файлах у репозиторії й редагуються вручну.
Деплой — Render (`render.yaml`), Gunicorn.

---

## Швидкий старт

Windows (PowerShell або cmd), з кореня репозиторію:

```bat
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python manage.py validate_catalog
.venv\Scripts\python manage.py runserver 4000
```

Або просто двічі клікни `run.cmd` — він провалідує довідники й підніме сервер
на **4000**.

macOS / Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py validate_catalog
python manage.py runserver 4000
```

Перевірка:

```bash
curl http://localhost:4000/api/tools            # голий масив із 8 інструментів
curl http://localhost:4000/api/tools/thermo     # один об'єкт
curl http://localhost:4000/api/tools/nope       # 404
curl http://localhost:4000/api/radio/stations   # голий масив із 12 станцій
curl http://localhost:4000/api/health           # {"ok": true}
```

На фронті достатньо `.env` у корені фронтового репо:

```
VITE_API_URL=http://localhost:4000
# опційно: примусово брати станції з API, без підміни демо
VITE_RADIO_DATA_SOURCE=api
```

Після перезапуску `npm run dev` каталог і радіо приходять з API.

---

## API

Контракт зафіксований фронтом (`src/lib/api.ts`, `src/lib/radioApi.ts`,
`src/data/types.ts`) і **не має обгорток**:

| Метод | Шлях | Відповідь |
|---|---|---|
| GET | `/api/tools` | `Tool[]` — голий масив, без пагінації |
| GET | `/api/tools/{slug}` | `Tool`, інакше `404` |
| GET | `/api/radio/stations` | `RadioStation[]` — голий масив |
| GET | `/api/health` | `{"ok": true}` |
| GET | `/api/schema/` | OpenAPI 3 |
| GET | `/api/docs/` | Swagger UI (CDN, без статики) |
| GET | `/` | короткий індекс API |

Слеш на кінці необов'язковий: `/api/tools`, `/api/tools/`,
`/api/tools/thermo`, `/api/tools/thermo/` — усі 200, без 301.

### Tool

Рівно вісім полів, без внутрішнього `sort_order`:

```json
{
  "slug": "geiger",
  "name": "Лічильник Гейгера",
  "category": "Симулятори",
  "description": "Детектор радіації для світу без жодної радіації. Клацає голосніше там, де небезпечніше.",
  "meta": "18 CPM",
  "accent": "green",
  "icon": "radar",
  "status": "ready"
}
```

Закриті списки значень:

- `category`: `Щоденні інструменти | Симулятори | Експерименти | Випадкове`
- `accent`: `red | blue | yellow | green`
- `icon`: `ruler radar gauge thermometer compass radio coin oscilloscope crt cellular sand`
- `status`: `ready | planned`

Необов'язкові фільтри (не ламають контракт):

```
GET /api/tools?category=Симулятори
GET /api/tools?status=ready
GET /api/tools?q=thermo
```

Невідоме значення енума → `400`, а не порожній масив (щоб одруківка не
виглядала як «немає даних»).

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

`streamUrl` — саме camelCase; `favicon` опційний і, якщо його немає, ключ
не віддається зовсім. `genre` — **відкритий** набір: невідомий жанр дає
порожній масив, а не 400. Аудіо браузер тягне напряму зі `streamUrl`;
бекенд звук не проксює.

```
GET /api/radio/stations?search=fip
GET /api/radio/stations?genre=Джаз
GET /api/radio/stations?search=Швейцарія&genre=Класика
```

`search` шукає за назвою, країною та жанром без урахування регістру;
`genre` — точний збіг без урахування регістру.

---

## Структура

```
manage.py
config/
  settings/
    base.py            спільне: застосунки, DRF без auth, CORS, DATABASES = {}
    dev.py             DEBUG=True, локальні хости
    prod.py            Render: обов'язковий секрет, HTTPS, HSTS
  urls.py              /api/... + /api/docs/
  wsgi.py, asgi.py
apps/
  common/
    datafiles.py       читання й перевірка JSON-файлів
    views.py           health check, корінь API
    urls.py
    management/commands/validate_catalog.py
    tests/
  tools/
    enums.py           закриті списки (дзеркало src/data/types.ts)
    models.py          frozen dataclass Tool + інваріанти
    repositories.py    читання tools.json, фільтри, пошук
    services.py        бізнес-логіка (поки тонка)
    serializers.py     контракт JSON + валідація query
    views.py           GET list / GET detail
    urls.py            маршрути без обов'язкового слеша
    data/tools.json    8 інструментів (єдине джерело на бекенді)
    tests/
  radio/
    models.py          frozen dataclass RadioStation + перевірка URL
    repositories.py    читання radio.stations.json, search/genre
    services.py
    serializers.py     camelCase-контракт
    views.py           GET /api/radio/stations
    urls.py
    data/radio.stations.json   12 станцій
    tests/
requirements.txt / requirements-dev.txt
render.yaml            Blueprint для Render
run.cmd                локальний запуск на 4000
```

Шари, зверху вниз — імпорти лише в цей бік:

```
views.py         HTTP: query-параметри, статус, серіалізація
  services.py    бізнес-логіка
    repositories.py  читання й фільтрація даних (JSON)
      models.py      доменні інваріанти
```

Уся робота з файлами — тільки в `repositories.py`. Якщо колись з'явиться БД,
зміниться лише цей шар; в'юхи, серіалізатори й тести контракту залишаться.

---

## Дані

| Файл | Що всередині |
|---|---|
| `apps/tools/data/tools.json` | 8 інструментів, поле `sort_order` визначає порядок |
| `apps/radio/data/radio.stations.json` | 12 станцій, ключ `streamUrl` |

Обидва файли — джерело правди на бекенді:

- каталог інструментів дзеркалить фронтовий `src/data/tools.local.ts`;
- станції — фронтовий демо-каталог `src/data/radio.stations.demo.ts`.
  Розбіжність — баг, а не «так і треба».

Перевірка без запуску сервера:

```bash
python manage.py validate_catalog            # підсумок
python manage.py validate_catalog --verbose  # кожен запис
```

Команда ловить битий JSON, одруківку в `category`/`accent`/`icon`/`status`,
дубль `slug`/`id`, відсутнє поле, неабсолютний `streamUrl`, порожній масив.

### Додати інструмент

1. Додати запис у `apps/tools/data/tools.json` (slug, поля, `sort_order`).
2. Якщо з'явився новий `icon` — спершу додати ключ у фронтовий
   `src/components/Icon.tsx`, потім у `apps/tools/enums.py` **і** у фронтовий
   `src/data/types.ts`. Інакше картка буде без іконки.
3. `python manage.py validate_catalog` → `python manage.py test`.

### Додати радіостанцію

1. Додати запис у `apps/radio/data/radio.stations.json` (`id` унікальний,
   `streamUrl` — абсолютний http(s)).
2. `python manage.py validate_catalog`.

---

## Тести та лінт

```bash
.venv\Scripts\python manage.py test      # 70 тестів
.venv\Scripts\ruff check .
.venv\Scripts\ruff format --check .
```

Усі тести — `SimpleTestCase`, бо бази немає. Що перевіряють:

- голий масив із 8 інструментів, рівно 8 полів без внутрішніх,
  порядок slug-ів, закриті енуми, 404 на невідомий slug, відсутність 301;
- фільтри `category`/`status`/`q`, 400 на одруківку в енумі;
- 12 радіостанцій, camelCase `streamUrl`, `search`/`genre`, порожній масив
  на невідомий жанр;
- health, корінь API, OpenAPI і Swagger UI;
- CORS (дозволений origin / preflight / чужий origin) для всіх ендпоінтів;
- валідацію JSON-довідників і гарантію, що справжнього бекенда БД немає.

---

## CORS

Дозволені origin-и задаються змінною `CORS_ALLOWED_ORIGINS` (через кому).
Дефолт: `http://localhost:8443`, `http://127.0.0.1:8443`, `http://localhost:5173`,
`http://127.0.0.1:5173`.

Для Vercel/Netlify-прев'ю зручніше регуляркою:

```
CORS_ALLOWED_ORIGIN_REGEXES=^https://.*\.vercel\.app$
```

Дозволені методи — `GET, HEAD, OPTIONS`, заголовки — `Accept, Content-Type`.
Фронт посилає лише `Accept`.

---

## Деплой на Render

1. Запуш репозиторій на GitHub (приватний — ок).
2. Render → **New → Blueprint** → вибери репозиторій: підхопиться `render.yaml`.
3. У дашборді впиши `CORS_ALLOWED_ORIGINS` = адреса задеплоєного фронту
   (наприклад `https://allthings.vercel.app`).
4. Перевір `https://<service>.onrender.com/api/health` → `{"ok": true}`.

Blueprint ставить `DJANGO_SETTINGS_MODULE=config.settings.prod`, генерує
`DJANGO_SECRET_KEY`, під час білда робить `pip install` + `validate_catalog`
і запускає `gunicorn`. Ні `migrate`, ні `seed`, ні `collectstatic` не потрібні:
дані лежать у репозиторії, статика не використовується.

Render free засинає після простою; перший запит може бути повільним
(10–30 с). Фронт це переживає: `lib/api.ts` повертає `null`, показується
локальний каталог. Наступний запит уже отримає API.

---

## Пов'язані документи

- `AGENTS.md` — правила репозиторію для людей і AI-агентів.
- Фронтовий `AGENTS.md` — контракт очима фронтенду.
