from flask import Flask, jsonify

app = Flask(__name__)

orders = [
    {'customerName': 'Anthony', 'order': 'T-Shirt'},
    {'customerName': 'Ahmed', 'order': 'Shoes'},
    {'customerName': 'Minh', 'order': 'Socks'},
]

@app.route('/', methods=['GET', 'POST'])
def orders():
    return jsonify( [
    {'customerName': 'Anthony', 'order': 'T-Shirt'},
    {'customerName': 'Ahmed', 'order': 'Shoes'},
    {'customerName': 'Minh', 'order': 'Socks'},
])

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error" : "not Found"}),404

@app.errorhandler(400)
def not_found(error):
    return jsonify({"error" : "bad request"}),400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=105)