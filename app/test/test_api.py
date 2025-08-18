from decimal import Decimal


def test_signup_returns_correct_status_code(api_client):
    signup_response = api_client.post("/api/v1/auth/signup",
                                      json={"email": "user1@mail.com", "password": "Pass1234567!", "name": "User1"})
    assert signup_response.status_code == 201


def test_signup_returns_token(api_client):
    signup_response = api_client.post("/api/v1/auth/signup",
                                      json={"email": "user2@mail.com", "password": "Pass1234567!", "name": "User2"})
    token = signup_response.json()["token"]
    assert token


def test_signin_returns_correct_status_code(api_client):
    api_client.post("/api/v1/auth/signup",
                    json={"email": "user3@mail.com", "password": "Pass1234567!", "name": "User3"})
    signin_response = api_client.post("/api/v1/auth/signin",
                                      json={"email": "user3@mail.com", "password": "Pass1234567!"})
    assert signin_response.status_code == 200


def test_signin_returns_token(api_client):
    api_client.post("/api/v1/auth/signup",
                    json={"email": "user4@mail.com", "password": "Pass1234567!", "name": "User4"})
    signin_response = api_client.post("/api/v1/auth/signin",
                                      json={"email": "user4@mail.com", "password": "Pass1234567!"})
    assert signin_response.json()["token"]


def test_duplicate_signup_fails(api_client):
    api_client.post("/api/v1/auth/signup", json={"email": "dup@mail.com", "password": "Pass1234567!", "name": "Dup"})
    duplicate_response = api_client.post("/api/v1/auth/signup",
                                         json={"email": "dup@mail.com", "password": "Pass1234567!", "name": "Dup"})
    assert duplicate_response.status_code == 400


def test_signin_invalid_credentials(api_client):
    signin_response = api_client.post("/api/v1/auth/signin", json={"email": "nouser@mail.com", "password": "bad"})
    assert signin_response.status_code == 401


def test_balance_get_returns_correct_status_code(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "bal1@mail.com", "password": "Pass1234567!", "name": "Bal1"}).json()["token"]

    balance_response = api_client.get("/api/v1/balance/", headers=auth_headers(token))
    assert balance_response.status_code == 200


def test_balance_topup_returns_correct_status_code(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "bal2@mail.com", "password": "Pass1234567!", "name": "Bal2"}).json()["token"]

    topup_response = api_client.post("/api/v1/balance/topup", headers=auth_headers(token), json={"amount": "10.00"})
    assert topup_response.status_code == 200


def test_balance_topup_updates_amount_correctly(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "bal3@mail.com", "password": "Pass1234567!", "name": "Bal3"}).json()["token"]

    balance_response = api_client.get("/api/v1/balance/", headers=auth_headers(token))
    initial_balance_amount = Decimal(balance_response.json()["amount"])

    topup_amount = Decimal("10.00")
    topup_response = api_client.post("/api/v1/balance/topup", headers=auth_headers(token),
                                     json={"amount": str(topup_amount)})
    balance_after_topup = Decimal(topup_response.json()["amount"])
    expected_balance_after_topup = initial_balance_amount + topup_amount
    assert balance_after_topup == expected_balance_after_topup


def test_balance_withdraw_returns_correct_status_code(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "bal4@mail.com", "password": "Pass1234567!", "name": "Bal4"}).json()["token"]

    api_client.post("/api/v1/balance/topup", headers=auth_headers(token), json={"amount": "10.00"})
    withdraw_response = api_client.post("/api/v1/balance/withdraw", headers=auth_headers(token),
                                        json={"amount": "5.00"})
    assert withdraw_response.status_code == 200


def test_balance_history_returns_correct_status_code(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "bal5@mail.com", "password": "Pass1234567!", "name": "Bal5"}).json()["token"]

    history_response = api_client.get("/api/v1/balance/history", headers=auth_headers(token))
    assert history_response.status_code == 200


def test_balance_history_contains_balance_field(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "bal6@mail.com", "password": "Pass1234567!", "name": "Bal6"}).json()["token"]

    history_response = api_client.get("/api/v1/balance/history", headers=auth_headers(token))
    history_data = history_response.json()
    assert "balance" in history_data


def test_balance_history_contains_transactions_field(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "bal7@mail.com", "password": "Pass1234567!", "name": "Bal7"}).json()["token"]

    history_response = api_client.get("/api/v1/balance/history", headers=auth_headers(token))
    history_data = history_response.json()
    assert "transactions" in history_data


def test_balance_history_includes_transactions_after_operations(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "bal8@mail.com", "password": "Pass1234567!", "name": "Bal8"}).json()["token"]

    api_client.post("/api/v1/balance/topup", headers=auth_headers(token), json={"amount": "10.00"})
    api_client.post("/api/v1/balance/withdraw", headers=auth_headers(token), json={"amount": "5.00"})

    history_response = api_client.get("/api/v1/balance/history", headers=auth_headers(token))
    history_data = history_response.json()
    assert len(history_data["transactions"]) >= 2


def test_withdraw_insufficient_funds(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "ins@mail.com", "password": "Pass1234567!", "name": "Ins"}).json()["token"]

    withdraw_response = api_client.post("/api/v1/balance/withdraw", headers=auth_headers(token),
                                        json={"amount": "999.00"})
    assert withdraw_response.status_code == 400


def test_prediction_invalid_file_rejected(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "pred@mail.com", "password": "Pass1234567!", "name": "Pred"}).json()["token"]

    prediction_response = api_client.post(
        "/api/v1/prediction/predict",
        headers=auth_headers(token),
        files={"file": ("test.txt", b"not-an-image", "text/plain")},
    )
    assert prediction_response.status_code == 400


def test_prediction_corrupted_image_rejected(api_client, auth_headers):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "cor@mail.com", "password": "Pass1234567!", "name": "Cor"}).json()["token"]

    prediction_response = api_client.post(
        "/api/v1/prediction/predict",
        headers=auth_headers(token),
        files={"file": ("bad.jpg", b"not-an-image", "image/jpeg")},
    )
    assert prediction_response.status_code == 400


def test_prediction_enqueue_returns_correct_status_code(api_client, auth_headers, small_png_bytes):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "ok1@mail.com", "password": "Pass1234567!", "name": "Ok1"}).json()["token"]

    png_bytes = small_png_bytes()
    prediction_response = api_client.post(
        "/api/v1/prediction/predict",
        headers=auth_headers(token),
        files={"file": ("img.png", png_bytes, "image/png")},
    )
    assert prediction_response.status_code == 200


def test_prediction_enqueue_returns_task_id_type(api_client, auth_headers, small_png_bytes):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "ok2@mail.com", "password": "Pass1234567!", "name": "Ok2"}).json()["token"]

    png_bytes = small_png_bytes()
    prediction_response = api_client.post(
        "/api/v1/prediction/predict",
        headers=auth_headers(token),
        files={"file": ("img.png", png_bytes, "image/png")},
    )
    task_id = prediction_response.json()["task_id"]
    assert isinstance(task_id, int)


def test_prediction_enqueue_deducts_balance(api_client, auth_headers, small_png_bytes):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "ok3@mail.com", "password": "Pass1234567!", "name": "Ok3"}).json()["token"]

    balance_before = api_client.get("/api/v1/balance/", headers=auth_headers(token)).json()["amount"]

    png_bytes = small_png_bytes()
    api_client.post(
        "/api/v1/prediction/predict",
        headers=auth_headers(token),
        files={"file": ("img.png", png_bytes, "image/png")},
    )

    balance_after = api_client.get("/api/v1/balance/", headers=auth_headers(token)).json()["amount"]
    assert str(balance_after) < str(balance_before)


def test_prediction_history_returns_correct_status_code(api_client, auth_headers, small_png_bytes):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "ok4@mail.com", "password": "Pass1234567!", "name": "Ok4"}).json()["token"]

    png_bytes = small_png_bytes()
    api_client.post(
        "/api/v1/prediction/predict",
        headers=auth_headers(token),
        files={"file": ("img.png", png_bytes, "image/png")},
    )

    history_response = api_client.get("/api/v1/prediction/history", headers=auth_headers(token))
    assert history_response.status_code == 200


def test_prediction_history_contains_task(api_client, auth_headers, small_png_bytes):
    token = api_client.post("/api/v1/auth/signup",
                            json={"email": "ok5@mail.com", "password": "Pass1234567!", "name": "Ok5"}).json()["token"]

    png_bytes = small_png_bytes()
    prediction_response = api_client.post(
        "/api/v1/prediction/predict",
        headers=auth_headers(token),
        files={"file": ("img.png", png_bytes, "image/png")},
    )
    task_id = prediction_response.json()["task_id"]

    history_response = api_client.get("/api/v1/prediction/history", headers=auth_headers(token))
    tasks = history_response.json()["tasks"]
    assert any(t["id"] == task_id for t in tasks)
