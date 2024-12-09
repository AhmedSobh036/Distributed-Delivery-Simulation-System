from flask import Flask, jsonify, request
from datetime import datetime
from jwt_module import validate_jwt
app = Flask(__name__)

orders = {}

@app.route('/', methods=['GET'])
def get_all_orders():
    token=request.headers.get("Authorization")
    
    if not validate_jwt(token):
        print("afsdfsdfsdfdsF 3"+token)
        return jsonify({"error": "invalid token"}), 401
    return jsonify(orders), 200

@app.route('/order/<upc>', methods=['GET'])
def get_order(upc):
    # Fetch the order by UPC_ID
    order = orders.get(upc)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    # Return the full order information
    token=request.headers.get("Authorization")
    if not validate_jwt(token):
        print("sdfdsfsf 1" + order)
        return jsonify({"error": "invalid token"}), 401
    return jsonify(order), 200


# Endpoint to add a new order
@app.route('/order', methods=['POST'])
def add_order():
    token=request.headers.get("Authorization")
    if not validate_jwt(token):
        print("sdfdsfsf 2" + order)
        return jsonify({"error": "invalid token"}), 401
        
    
    data = request.get_json()
    upc_id = f"UPC_{len(orders) + 1}"  
    
    orders[upc_id] = {
        "UPC_ID": upc_id,
        "client_id": data.get("client_id"),
        "order_id": data.get("order_id"),
        "product": data.get("product"),
        "quantity": data.get("quantity"),
        "date_time": data.get("date_time", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        "carrier_info": {
            "UPCid": data.get("UPCid"),
            "state": data.get("state", "Processing"),
            "country": data.get("country", "Canada"),
            "province": data.get("province", "Quebec"),
            "city": data.get("city", "Montreal"),
            "postal": data.get("postal"),
            "address": data.get("address")
        }
    }
    return jsonify({"message": "Order added successfully", "UPC_ID": upc_id}), 201
    

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
