import requests
import json

def make_request():
    url = "http://10.172.18.106:105"
    response = requests.get(url)
    response_json = response.json()
    print(response_json)
    return response_json

live_data=make_request()

'''
Dashboard
Example from 
https://dash.plotly.com/dash-daq
https://dash.plotly.com/dash-core-components/interval
'''
from dash import Dash, html, dcc, Input, Output, callback
import dash_daq as daq

app = Dash(__name__)

app.layout = html.Div([
    html.P( 'Client Name: ' + live_data[0]["customerName"],
            id='name-1',
            style={
            'display': 'inline-block',
            'margin-left': '5px'
            }
    ),
    html.P( 'Order: ' + live_data[0]["order"],
            id='order-1',
            style={
            'display': 'inline-block',
            'margin-left': '5px'
            }
    ),
    html.P( 'Client Name: ' + live_data[1]["customerName"],
            id='name-2',
            style={
            'display': 'inline-block',
            'margin-left': '5px'
            }
    ),
    html.P( 'Order: ' + live_data[1]["order"],
            id='order-2',
            style={
            'display': 'inline-block',
            'margin-left': '5px'
            }
    ),
    html.P( 'Client Name: ' + live_data[2]["customerName"],
            id='name-3',
            style={
            'display': 'inline-block',
            'margin-left': '5px'
            }
    ),
    html.P( 'Order: ' + live_data[2]["order"],
            id='order-3',
            style={
            'display': 'inline-block',
            'margin-left': '5px'
            }
    )
    
    # dcc.Interval(
    #     id='interval-component',
    #     interval=5*1000, # in milliseconds
    #     n_intervals=0
    # ),
])

# value=make_request()
# @callback(
#     Output('name-1', 'value'),
#     Output('name-2', 'value'),
#     Output('name-3', 'value'),
#     Output('order-1', 'value'),
#     Output('order-2', 'value'),
#     Output('order-3', 'children'),

#     Input('interval-component', 'n_intervals')
# )
# def update_thermometer(n_intervals): 
#     value=make_request()
#     return (value[0]["temperatureC"],value[1]["temperatureC"],value[2]["temperatureC"],value[3]["temperatureC"],value[4]["temperatureC"],'Date: ' + value[0]["date"],'Date: ' + value[1]["date"],'Date: ' + value[2]["date"],'Date: ' + value[3]["date"],'Date: ' + value[4]["date"],"Summary: " + value[0]["summary"],"Summary: " + value[1]["summary"],"Summary: " + value[2]["summary"],"Summary: " + value[3]["summary"],"Summary: " + value[4]["summary"])


if __name__ == '__main__':
    app.run(debug=True,host = '10.172.18.106', port=8050)
