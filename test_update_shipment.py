import requests

def test_update_shipment():
    url = "http://127.0.0.1:5001/shipment/UPC_1"
    update_data = {
        "state": "delivered",
        "datetime": "2024-11-02-14:00:00"
    }

    response = requests.put(url, json=update_data)
    print(response.status_code)
    print(response.json())

if __name__ == "__main__":
    test_update_shipment()