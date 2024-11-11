from flask import Flask, jsonify, request

app = Flask(__name__)

# Mock data representing shipments
shipments = {
    "UPC_1": {
        "UPC_ID": "UPC_1",
        "state": "in origin",
        "locations": {
            "country_destination": {"province": "QC", "city": "Montreal", "postal_code": "H3A 1B1"},
        },
        "datetime": "2024-10-31-10:40:22"
    }
}

@app.route('/', methods=['GET'])
def get_all_shipments():
    return jsonify(shipments), 200

# Endpoint to get shipment status
@app.route('/shipment/<upc>', methods=['GET'])
def get_shipment(upc):
    shipment = shipments.get(upc)
    if not shipment:
        return jsonify({"error": "Shipment not found"}), 404

    response = {
        "UPC_ID": upc,
        "state": shipment["state"],
        "datetime": shipment["datetime"]
    }

    # Return only necessary information based on the current state
    if shipment["state"] == "in origin":
        response.update(shipment["locations"]["country_destination"])
    
    return jsonify(response), 200

# Endpoint to add a new shipment
@app.route('/shipment', methods=['POST'])
def add_shipment():
    data = request.get_json()
    upc = f"UPC_{len(shipments) + 1}"
    shipments[upc] = {
        "UPC_ID": upc,
        "state": data.get("state", "in origin"),
        "locations": data.get("locations", {}),
        "datetime": data.get("datetime")
    }
    return jsonify({"message": "Shipment added successfully"}), 201

# Endpoint to update the state of an existing shipment
@app.route('/shipment/<upc>', methods=['PUT'])
def update_shipment(upc):
    shipment = shipments.get(upc)
    if not shipment:
        return jsonify({"error": "Shipment not found"}), 404
    data = request.get_json()
    shipment["state"] = data.get("state", shipment["state"])
    shipment["datetime"] = data.get("datetime", shipment["datetime"])
    return jsonify({"message": "Shipment updated successfully"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)