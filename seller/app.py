from flask import Flask, jsonify, request

app = Flask(__name__)

# Mock data representing orders
orders = {
    "UPC_1": {
        "UPC_ID": "UPC_1",
        "client_info": {
            "product_id": "12345",
            "name": "Victor Ponce",
            "phone": "5141234560",
            "destination": {
                "country": "Canada",
                "province": "QC",
                "city": "Montreal",
                "postal_code": "H3A 1B1",
                "latitude": 45.5017,
                "longitude": -73.5673,
                "door": "1007"
            }
        },
        "locations": ["seller_warehouse_bin", "truck_origin", "distribution_center", "buyer’s_home"],
        "datetime": "2024-10-31-10:35:22"
    }
}

@app.route('/', methods=['GET'])
def get_all_orders():
    return jsonify(orders), 200

# Endpoint to get order information based on location
@app.route('/order/<upc>/<location>', methods=['GET'])
def get_order(upc, location):
    order = orders.get(upc)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    response = {"UPC_ID": upc, "datetime": order["datetime"]}
    
    if location == "country_destination":
        response["country"] = order["client_info"]["destination"]["country"]
    elif location == "postal_code_destination":
        response["postal_code"] = order["client_info"]["destination"]["postal_code"]
    elif location == "door_destination":
        response["door_number"] = order["client_info"]["destination"]["door"]
        response["client_name"] = order["client_info"]["name"]
        response["phone"] = order["client_info"]["phone"]
    else:
        return jsonify({"error": "Invalid location"}), 400

    return jsonify(response), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)