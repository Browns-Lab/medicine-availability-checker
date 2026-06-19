def test_health_check(client):
    """
    Test the root endpoint for health check.
    """
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "project": "Medicine Availability API"
    }

def test_cors_headers(client):
    """
    Test that CORS headers are correctly returned for preflight requests.
    """
    headers = {
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "content-type",
    }
    response = client.options("/", headers=headers)
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") in ["*", "http://localhost:5173"]
