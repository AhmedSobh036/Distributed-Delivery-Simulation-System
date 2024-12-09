from flask import Flask, jsonify, request
from jwt_module import validate_jwt

app = Flask(__name__)

shipments = {}

@app.route('/', methods=['GET'])
def get_all_shipments():
    token = request.headers.get("Authorization")
    if not validate_jwt(token):
        print(f"Invalid token: {token}")
        return jsonify({"error": "invalid token"}), 401

    return jsonify(shipments), 200

@app.route('/shipment/<upc>', methods=['GET'])
def get_shipment(upc):
    token = request.headers.get("Authorization")
    if not validate_jwt(token):
        print(f"Invalid token: {token}")
        return jsonify({"error": "invalid token"}), 401

    shipment = shipments.get(upc)
    if not shipment:
        return jsonify({"error": "Shipment not found"}), 404

    response = {
        "UPC_ID": upc,
        "state": shipment["state"],
        "datetime": shipment["datetime"]
    }

    if shipment["state"] == "in origin":
        response.update({
            "country": shipment["carrier_info"]["country"],
            "province": shipment["carrier_info"]["province"],
            "city": shipment["carrier_info"]["city"],
            "postal": shipment["carrier_info"]["postal"],
            "address": shipment["carrier_info"]["address"]
        })

    return jsonify(response), 200

@app.route('/shipment', methods=['POST'])
def add_shipment():
    token = request.headers.get("Authorization")
    if not validate_jwt(token):
        print(f"Invalid token: {token}")
        return jsonify({"error": "invalid token"}), 401

    data = request.get_json()
    upc = f"UPC_{len(shipments) + 1}"  

    shipments[upc] = {
        "UPC_ID": upc,
        "state": data.get("state", "in origin"),
        "datetime": data.get("datetime"),
        "carrier_info": {
            "UPCid": data.get("UPCid"),
            "country": data.get("country", "Canada"),
            "province": data.get("province", "Quebec"),
            "city": data.get("city", "Montreal"),
            "postal": data.get("postal"),
            "address": data.get("address")
        }
    }
    return jsonify({"message": "Shipment added successfully", "UPC_ID": upc}), 201

@app.route('/shipment/<upc>', methods=['PUT'])
def update_shipment(upc):
    token = request.headers.get("Authorization")
    if not validate_jwt(token):
        print(f"Invalid token: {token}")
        return jsonify({"error": "invalid token"}), 401

    shipment = shipments.get(upc)
    if not shipment:
        return jsonify({"error": "Shipment not found"}), 404

    data = request.get_json()
    shipment["state"] = data.get("state", shipment["state"])
    shipment["datetime"] = data.get("datetime", shipment["datetime"])
    shipment["carrier_info"].update({
        "country": data.get("country", shipment["carrier_info"]["country"]),
        "province": data.get("province", shipment["carrier_info"]["province"]),
        "city": data.get("city", shipment["carrier_info"]["city"]),
        "postal": data.get("postal", shipment["carrier_info"]["postal"]),
        "address": data.get("address", shipment["carrier_info"]["address"])
    })
    return jsonify({"message": "Shipment updated successfully"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
