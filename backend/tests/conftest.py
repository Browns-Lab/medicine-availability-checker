# pyrefly: ignore [missing-import]
import pytest
# pyrefly: ignore [missing-import]
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db  

@pytest.fixture
def mock_db(mocker):
    """
    Fixture to create a mock database session using pytest-mock.
    """
    mock_session = mocker.MagicMock()
    return mock_session

@pytest.fixture
def client(mock_db):
    """
    Fixture to create a TestClient with app.database.get_db overridden by mock_db.
    """
    def override_get_db():
        try:
            yield mock_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    
    # Clean up dependencies override after the test session finishes
    app.dependency_overrides.clear()
