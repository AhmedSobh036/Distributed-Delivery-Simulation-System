from flask import Flask, jsonify, request

app = Flask(__name__)

# Mock data representing shipments
shipments = {
    "UPC_1": {
        "UPC_ID": "UPC_1",
        "state": "in origin",
        "locations": {
            "country_destination": {"province": "QC", "city": "Montreal", "postal_code": "H3A 1B1"},
            "door_man": {"door_number": "1007", "client_name": "Victor Ponce", "phone": "5141234560"}
        },
        "datetime": "2024-10-31-10:40:22"
    }
}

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
    elif shipment["state"] == "in destination":
        response.update(shipment["locations"]["door_man"])
    
    return jsonify(response), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)