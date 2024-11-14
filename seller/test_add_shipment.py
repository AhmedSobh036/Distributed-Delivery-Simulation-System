import requests

def test_add_shipment():
    url = "http://127.0.0.1:5001/shipment"
    shipment_data = {
        "state": "in transit",
        "locations": {
            "country_destination": {"province": "ON", "city": "Toronto", "postal_code": "M5H 2N2"}
        },
        "datetime": "2024-11-01-12:00:00"
    }

    response = requests.post(url, json=shipment_data)
    print(response.status_code)
    print(response.json())

if __name__ == "__main__":
    test_add_shipment()