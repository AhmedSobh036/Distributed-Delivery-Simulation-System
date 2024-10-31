from flask import Flask, request, jsonify

app = Flask(__name__)

orders = [
    {'customerName': 'Anthony', 'order': 'T-Shirt'},
    {'customerName': 'Ahmed', 'order': 'Shoes'},
    {'customerName': 'Minh', 'order': 'Socks'},
]

@app.get('/', methods=['GET', 'POST'])
def orders():
    return jsonify(orders)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=105)