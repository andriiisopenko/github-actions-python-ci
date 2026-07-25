import pytest

from app import app
from db import ProductModel, db


@pytest.fixture
def client():
    app.config["TESTING"] = True

    db.init(":memory:")
    db.connect()
    db.create_tables([ProductModel])

    with app.test_client() as test_client:
        yield test_client

    db.drop_tables([ProductModel])
    db.close()


def test_get_empty_product_list(client):
    response = client.get("/api/products")

    assert response.status_code == 200
    assert response.get_json() == []


def test_create_and_get_product(client):
    create_response = client.post(
        "/api/products",
        json={
            "name": "Laptop",
            "price": 1000
        }
    )

    assert create_response.status_code == 201

    created_product_id = create_response.get_json()["productId"]

    get_response = client.get(
        f"/api/products/{created_product_id}"
    )

    assert get_response.status_code == 200
    assert get_response.get_json() == {
        "id": created_product_id,
        "name": "Laptop",
        "price": 1000
    }


def test_update_and_delete_product(client):
    create_response = client.post(
        "/api/products",
        json={
            "name": "Keyboard",
            "price": 50
        }
    )

    product_id = create_response.get_json()["productId"]

    update_response = client.patch(
        f"/api/products/{product_id}",
        json={
            "name": "Mechanical Keyboard",
            "price": 80
        }
    )

    assert update_response.status_code == 200
    assert update_response.get_json() == {
        "message": "Product updated successfully."
    }

    get_response = client.get(
        f"/api/products/{product_id}"
    )

    assert get_response.get_json() == {
        "id": product_id,
        "name": "Mechanical Keyboard",
        "price": 80
    }

    delete_response = client.delete(
        f"/api/products/{product_id}"
    )

    assert delete_response.status_code == 200
    assert delete_response.get_json() == {
        "message": "Product deleted."
    }

    missing_product_response = client.get(
        f"/api/products/{product_id}"
    )

    assert missing_product_response.status_code == 404


def test_health_check(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "ok",
        "service": "product-api"
    }


def test_api_info(client):
    response = client.get("/api/info")

    assert response.status_code == 200
    assert response.get_json() == {
        "name": "product-api",
        "version": "1.0.1"
    }
