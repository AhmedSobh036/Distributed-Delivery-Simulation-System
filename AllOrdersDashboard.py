import requests
from dash import Dash, html, dcc, Input, Output
import dash_daq as daq
import json

def fetch_data():
    seller_url = "http://localhost:5000"  
    carrier_url = "http://localhost:5001"

    try:
        seller_response = requests.get(seller_url)
        seller_data = seller_response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from Seller API: {e}")
        seller_data = {}

    try:
        carrier_response = requests.get(carrier_url)
        carrier_data = carrier_response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from Carrier API: {e}")
        carrier_data = {}

    combined_data = []
    for upc, order in seller_data.items():
        shipment = carrier_data.get(upc, {})
        combined_data.append({
            "client_name": order["client_id"],
            "order_id": order["order_id"],
            "product": order["product"],
            "quantity": order["quantity"],
            "state": shipment.get("state", "Unknown"),
            "location": f"{shipment.get('city', '')}, {shipment.get('province', '')}",
            "datetime": shipment.get("datetime", ""),
            "upc": upc  # Add UPC here for filtering
        })

    return combined_data

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Order and Shipment Dashboard"),

    # Input field to filter by UPC ID
    html.Label("Enter UPC ID to filter order:"),
    dcc.Input(id="upc-id-input", type="text", placeholder="Enter UPC ID"),

    html.Div(id='order-container'),

    dcc.Interval(
        id='interval-component',
        interval=1000, 
        n_intervals=0
    ),
])

@app.callback(
    Output('order-container', 'children'),
    [Input('interval-component', 'n_intervals'),
     Input('upc-id-input', 'value')]  # Adding the UPC input to the callback
)
def update_dashboard(n_intervals, upc_id):
    live_data = fetch_data()

    # Filter orders if UPC ID is provided
    if upc_id:
        live_data = [data for data in live_data if data['upc'] == upc_id]

    # Display filtered or all orders
    order_elements = []
    for data in live_data:
        order_elements.append(
            html.Div([
                html.P(f"Client Name: {data['client_name']}"),
                html.P(f"Order ID: {data['order_id']}"),
                html.P(f"Product: {data['product']}"),
                html.P(f"Quantity: {data['quantity']}"),
                html.P(f"Shipment Status: {data['state']}"),
                html.P(f"Location: {data['location']}"),
                html.P(f"Last Updated: {data['datetime']}"),
                html.Hr()
            ], style={'margin': '10px', 'padding': '10px', 'border': '1px solid #ccc'})
        )

    return order_elements

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)
