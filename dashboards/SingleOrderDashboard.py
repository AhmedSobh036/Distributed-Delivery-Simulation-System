import requests
from dash import Dash, html, dcc, Input, Output
from dash.exceptions import PreventUpdate
from jwt_module import generate_jwt
# Function to fetch data for a specific order using UPC_ID
def fetch_order_data(upc_id):
    seller_url = f"http://localhost:5000/order/{upc_id}"
    carrier_url = f"http://localhost:5001/shipment/{upc_id}"

    token = generate_jwt()

    headers = {"Authorization": token}
    seller_data = {}
    carrier_data = {}

    try:
        # Fetch order from Seller API
        seller_response = requests.get(seller_url, headers=headers)
        if seller_response.status_code == 200:
            seller_data = seller_response.json()
        else:
            print(f"Error fetching data from Seller API: {seller_response.status_code} - {seller_response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from Seller API: {e}")

    try:
        # Fetch shipment from Carrier API
        carrier_response = requests.get(carrier_url, headers=headers)
        if carrier_response.status_code == 200:
            carrier_data = carrier_response.json()
        else:
            print(f"Error fetching data from Carrier API: {carrier_response.status_code} - {carrier_response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from Carrier API: {e}")

    # Combine data from both APIs
    order_data = {
        "client_name": seller_data.get("client_id", "Unknown"),
        "order_id": seller_data.get("order_id", "Unknown"),
        "product": seller_data.get("product", "Unknown"),
        "quantity": seller_data.get("quantity", "Unknown"),
        "state": carrier_data.get("state", "Unknown"),
        "location": f"{carrier_data.get('carrier_info', {}).get('city', '')}, {carrier_data.get('carrier_info', {}).get('province', '')}",
        "datetime": carrier_data.get("datetime", "Unknown"),
    }
    return order_data

# Initialize Dash app
app = Dash(__name__)

# Define app layout
app.layout = html.Div([
    dcc.Location(id="url", refresh=False),  # To capture the URL
    html.H1("Single Order Dashboard"),
    html.Div(id='order-details', style={'margin': '20px', 'padding': '10px', 'border': '1px solid #ccc'})
])

# Define callback for fetching and displaying order data based on UPC_ID from URL
@app.callback(
    Output('order-details', 'children'),
    Input('url', 'pathname')
)
def update_order_details(pathname):
    # Extract UPC_ID from the URL (e.g., "/UPC_1")
    if not pathname or pathname == "/":
        return "No UPC_ID provided in the URL."

    upc_id = pathname.lstrip("/")
    if not upc_id:
        raise PreventUpdate

    # Fetch the order data for the given UPC_ID
    order_data = fetch_order_data(upc_id)

    if not order_data or order_data["order_id"] == "Unknown":
        return f"No order data found for the provided UPC_ID: {upc_id}"

    # Display order details
    return html.Div([
        html.P(f"Client Name: {order_data['client_name']}"),
        html.P(f"Order ID: {order_data['order_id']}"),
        html.P(f"Product: {order_data['product']}"),
        html.P(f"Quantity: {order_data['quantity']}"),
        html.P(f"Shipment Status: {order_data['state']}"),
        html.P(f"Location: {order_data['location']}"),
        html.P(f"Last Updated: {order_data['datetime']}")
    ])

# Run the app
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8051)
