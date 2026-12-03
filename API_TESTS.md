# API-тесты IT-Mentor: две реализации, один контракт

Одна информационная система реализована на двух стеках, чтобы сравнить технологии.
Оба бэкенда проверяются **одинаковым набором сценариев API-01…API-13**:
номера, названия и ожидания совпадают, отличаются только язык и инструменты.

| | [it-mentor-platform](https://github.com/RReval102/it-mentor-platform) | [it-mentor-platform2](https://github.com/RReval102/it-mentor-platform2) |
|---|---|---|
| Бэкенд | Python · FastAPI | Node.js · Express 5 |
| СУБД | PostgreSQL (реляционная) · SQLAlchemy | MongoDB (документная) · Mongoose |
| Фронтенд | HTML / CSS / JavaScript | React + Vite |
| API-тесты | pytest + TestClient (httpx) | Jest + Supertest |
| БД в тестах (CI) | PostgreSQL 16 в `services` | MongoDB 7 в `services` |
| E2E | Playwright | Cypress |
| Файл тестов | [`tests/test_api.py`](https://github.com/RReval102/it-mentor-platform/blob/main/tests/test_api.py) | [`backend/tests/api.test.js`](https://github.com/RReval102/it-mentor-platform2/blob/main/backend/tests/api.test.js) |
| Запуски | [Actions](https://github.com/RReval102/it-mentor-platform/actions) | [Actions](https://github.com/RReval102/it-mentor-platform2/actions) |
| Allure-отчёт | [Pages → /allure-report/](https://rreval102.github.io/it-mentor-platform/allure-report/) | [Pages → /allure-report/](https://rreval102.github.io/it-mentor-platform2/allure-report/) |

## Где смотреть результаты

Тесты запускаются только в GitHub Actions: при каждом push и pull request в `main`,
а ещё вручную кнопкой **Run workflow**.

- **Actions → запуск → Summary:** таблица «Сценарий / Тест / Результат / Время»
  и ссылка на отчёт.
- **GitHub Pages → `/allure-report/`:** Allure-отчёт. Он публикуется и тогда, когда тесты упали,
  чтобы было видно, что именно сломалось.
- Если API-тест упал, workflow становится красным.

## Контракт API

`POST /api/courses`: создать курс.

- Тело: `{"title": string, "description": string}`, `title` непустой.
- Успех: `201` и `{"id", "title", "description"}`. `id` назначает сервер.
- Ошибка валидации или битый JSON: `422` и `{"detail": ...}`. В БД при этом ничего не записывается.

`GET /api/courses`: список курсов.

- `200` и `[{"id", "title", "description"}, ...]` в порядке создания.

## Сценарии

| № | Сценарий | Ожидание |
|---|---|---|
| API-01 | GET на пустой базе | `200`, `[]` |
| API-02 | POST валидного курса | `201`, поля совпадают с отправленными, есть `id` |
| API-03 | Созданный курс виден в GET | список = `[созданный курс]`, тот же `id` |
| API-04 | Два курса | разные `id`, GET отдаёт в порядке создания |
| API-05 | Форма ответа | ровно `id`, `title`, `description`, без служебных полей (`_id`, `__v`) |
| API-06 | Кириллица, эмодзи, `<>&«»`, `\n`, `\t` | сохраняются и читаются без искажений |
| API-07 | POST без `title` | `422`, ничего не записано |
| API-08 | POST без `description` | `422`, ничего не записано |
| API-09 | `title` — число | `422`, ничего не записано |
| API-10 | `title` — пустая строка | `422`, ничего не записано |
| API-11 | Битый JSON | `422`, ничего не записано |
| API-12 | В теле чужой `id` и лишние поля | игнорируются, `id` назначает сервер |
| API-13 | Заголовок ответа | `Content-Type: application/json` для GET и POST |

## Изолированность тестов

Каждый тест начинается с пустой БД: в pytest пересоздаются таблицы, в Jest удаляется база.
Порядок запуска поэтому не важен, и тесты никогда не трогают рабочие данные.
Без CI тесты Python-версии берут временный SQLite-файл, а Node-версии — MongoDB в памяти.

## Чем реализации отличаются (материал для этапа 4)

| Аспект | Python / FastAPI | Node.js / Express |
|---|---|---|
| Валидация входных данных | декларативно: Pydantic-схема, `Field(min_length=1)` | вручную: функция `validateCourse` |
| `422` при ошибке | из коробки, с подробным описанием поля | нужно задать самому, в том числе для битого JSON |
| Тип `id` | целое число (автоинкремент PostgreSQL) | строка ObjectId из 24 hex-символов |
| Форма ответа | задаётся `response_model` | задаётся `toJSON`-трансформацией схемы |
| Порядок выдачи | `ORDER BY id`: без него PostgreSQL порядок не гарантирует | сортировка по `_id`: ObjectId растёт со временем |
| Схема данных | жёсткая, таблица в SQL | гибкая, коллекция документов |

До выравнивания по этому контракту Node-версия отдавала в GET `_id` и `__v` вместо `id`
и принимала курс без полей (`201`). Это ровно то, что ловят сценарии API-05 и API-07…API-11.
