import requests

def test_add_order():
    url = "http://127.0.0.1:5000/order"
    order_data = {
        "product_id": "67890",
        "name": "John Doe",
        "phone": "1234567890",
        "country": "USA",
        "province": "CA",
        "city": "Los Angeles",
        "postal_code": "90001",
        "latitude": 34.0522,
        "longitude": -118.2437,
        "door": "101",
        "locations": ["seller_warehouse_bin", "truck_origin", "distribution_center", "buyer’s_home"],
        "datetime": "2024-11-01-12:00:00"
    }

    response = requests.post(url, json=order_data)
    print(response.status_code)
    print(response.json())

if __name__ == "__main__":
    test_add_order()