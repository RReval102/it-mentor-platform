"""API-тесты IT-Mentor: Python / FastAPI / SQLAlchemy.

Номера сценариев API-01…API-13 совпадают с тестами Node-версии
(github.com/RReval102/it-mentor-platform2, backend/tests/api.test.js),
общий контракт — в API_TESTS.md.
"""
import allure

URL = "/api/courses"
COURSE = {"title": "PostgreSQL & FastAPI", "description": "Продвинутый курс по базам данных"}
FIELDS = {"id", "title", "description"}


def create(client, payload=COURSE):
    return client.post(URL, json=payload)


def assert_rejected(response, client):
    """Невалидный запрос: 422, ошибка в поле detail, в БД ничего не записано."""
    assert response.status_code == 422
    assert "detail" in response.json()
    assert client.get(URL).json() == []


@allure.title("API-01 GET на пустой базе: 200 и пустой список")
def test_api_01_empty_list(client):
    response = client.get(URL)

    assert response.status_code == 200
    assert response.json() == []


@allure.title("API-02 POST валидного курса: 201 и курс с присвоенным id")
def test_api_02_create_course(client):
    response = create(client)

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == COURSE["title"]
    assert body["description"] == COURSE["description"]
    # В реляционной БД id — целое число из автоинкремента
    assert isinstance(body["id"], int)


@allure.title("API-03 Созданный курс появляется в GET с тем же id")
def test_api_03_created_course_is_listed(client):
    created = create(client).json()

    courses = client.get(URL).json()

    assert courses == [created]


@allure.title("API-04 Два курса: разные id, GET отдаёт в порядке создания")
def test_api_04_two_courses_order_and_ids(client):
    first = create(client, {"title": "Курс 1", "description": "Первый"}).json()
    second = create(client, {"title": "Курс 2", "description": "Второй"}).json()

    courses = client.get(URL).json()

    assert first["id"] != second["id"]
    assert [c["title"] for c in courses] == ["Курс 1", "Курс 2"]


@allure.title("API-05 Ответы содержат ровно поля id, title, description")
def test_api_05_response_shape(client):
    created = create(client).json()
    listed = client.get(URL).json()

    assert set(created) == FIELDS
    assert all(set(course) == FIELDS for course in listed)


@allure.title("API-06 Кириллица, эмодзи и спецсимволы сохраняются без искажений")
def test_api_06_unicode_roundtrip(client):
    payload = {
        "title": "Тестирование API: «кавычки», эмодзи 🚀 & <теги>",
        "description": "строка 1\nстрока 2\t— таб и тире",
    }

    created = create(client, payload).json()
    listed = client.get(URL).json()[0]

    assert created["title"] == listed["title"] == payload["title"]
    assert created["description"] == listed["description"] == payload["description"]


@allure.title("API-07 POST без title: 422, ничего не записано")
def test_api_07_missing_title(client):
    assert_rejected(create(client, {"description": "Без названия"}), client)


@allure.title("API-08 POST без description: 422, ничего не записано")
def test_api_08_missing_description(client):
    assert_rejected(create(client, {"title": "Без описания"}), client)


@allure.title("API-09 title не строка (число): 422, ничего не записано")
def test_api_09_title_wrong_type(client):
    assert_rejected(create(client, {"title": 123, "description": "Число вместо строки"}), client)


@allure.title("API-10 Пустой title: 422, ничего не записано")
def test_api_10_empty_title(client):
    assert_rejected(create(client, {"title": "", "description": "Пустое название"}), client)


@allure.title("API-11 Битый JSON в теле: 422, ничего не записано")
def test_api_11_malformed_json(client):
    response = client.post(
        URL, content='{"title": "Сломан', headers={"Content-Type": "application/json"}
    )

    assert_rejected(response, client)


@allure.title("API-12 Клиентский id и лишние поля игнорируются")
def test_api_12_client_id_and_extra_fields_ignored(client):
    payload = {**COURSE, "id": 999, "author": "hacker"}

    created = create(client, payload).json()

    assert created["id"] != 999
    assert set(created) == FIELDS


@allure.title("API-13 Ответы GET и POST отдаются как application/json")
def test_api_13_json_content_type(client):
    post_response = create(client)
    get_response = client.get(URL)

    assert post_response.headers["content-type"].startswith("application/json")
    assert get_response.headers["content-type"].startswith("application/json")
