import os
import tempfile

import pytest

# Тесты не должны трогать рабочую БД, поэтому DATABASE_URL всегда подменяется:
# в CI берётся TEST_DATABASE_URL (PostgreSQL из services), иначе — временный SQLite-файл.
# Подмена делается до импорта main, потому что движок БД создаётся при импорте.
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL") or (
    "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db").replace("\\", "/")
)

from fastapi.testclient import TestClient  # noqa: E402

from main import Base, app, engine  # noqa: E402


@pytest.fixture(autouse=True)
def clean_db():
    """Каждый тест начинается с пустой таблицей — тесты не зависят друг от друга."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    return TestClient(app)
