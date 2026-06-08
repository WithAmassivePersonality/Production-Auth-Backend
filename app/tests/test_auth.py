from app.models.user import User

def test_register_user(client):

    response = client.post(
        "/auth/register",
        json = {
            "email": "test@example.com",
            "password": "password123"
        }
    )
    print(response.json())
    data = response.json()

    assert response.status_code == 200
    assert "verify" in data["message"].lower()
    

def test_login_flow(client,db):

    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )
    user = db.query(User).filter(User.email == "test@example.com").first()
    user.is_verified = True
    db.commit()


    response = client.post(
        "/auth/login",
        json = {
            "email": "test@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert "access_token" in data["data"]

def test_protected_route(client):
    response = client.get("/auth/me")

    assert response.status_code in [401, 403]

def test_protected_route_with_token(client,db):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )   
    user = db.query(User).filter(User.email == "test@example.com").first()
    user.is_verified = True
    db.commit()

    login = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )

    token = login.json()["data"]["access_token"]

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

def test_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": "Bearer invalidtoken123"
        }
    )

    assert response.status_code in [401,403]

def test_register_does_not_fail_email(client):
    
    response = client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 200


def test_password_test(client):
    client.post(
        "/auth/register",
        json= {
            "email": "test@example.com",
            "password": "password123"
        }
    )

    response = client.post(
        "/auth/forgot-password",
        json = {
            "email": "test@example.com"
        }
    )

    assert response.status_code == 200


    