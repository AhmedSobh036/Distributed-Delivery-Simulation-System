import paho.mqtt.client as mqtt
import time
import json
import requests
from datetime import datetime
import threading

# from camera import camera
from jwt_module import generate_jwt

# broker_hostname = "localhost"
# port = 1883

# #neede qr code reader to give back the specific url
# seller_api_url = "http://localhost:5000" 
# carrier_api_url = "http://localhost:5001"

# Load configuration from config.json
with open('config.json', 'r') as config_file:
    config = json.load(config_file)

broker_hostname = config['mqtt']['broker_hostname']
port = config['mqtt']['port']
topics = [
    {"order": "store/order1", "qr": "store/qr1", "status": "store/status1"},
    {"order": "store/order2", "qr": "store/qr2", "status": "store/status2"},
    {"order": "store/order3", "qr": "store/qr3", "status": "store/status3"}
]
username = config['mqtt']['username']
password = config['mqtt']['password']

seller_api_url = config['api']['seller_api_url']
carrier_api_url = config['api']['carrier_api_url']

client = mqtt.Client(client_id="Client1", callback_api_version=mqtt.CallbackAPIVersion.VERSION2, userdata=None)
# client.username_pw_set(username="ahmed", password="1221")

# cam= camera.Camera

def on_connect(client, userdata, flags, reason_code, properties):
    print("CONNACK received with code %s." % reason_code)
    if not reason_code.is_failure:
        print("connected")
    else:
        print("could not connect, return code:", reason_code)
        client.disconnect()
        
client.on_connect=on_connect
client.username_pw_set(username=username, password=password)
client.connect(broker_hostname, port, 60)
client.loop_start()

orders = [
    {
        "client_id": "001",
        "order_id": "001",
        "product": "Phone",
        "quantity": 1,
        "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    },
    {
        "client_id": "002",
        "order_id": "002",
        "product": "Shoes",
        "quantity": 1,
        "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    },
    {
        "client_id": "003",
        "order_id": "003",
        "product": "Shirt",
        "quantity": 1,
        "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
]

carriers = [
    {
        "UPCid": "123456789",
        "state": "Processing",
        "country": "Canada",
        "province": "Quebec",
        "city": "Montreal",
        "street": "Dawson Lane",
        "postal": "R1P2B8",
        "address": "1234"
    },
    {
        "UPCid": "223456789",
        "state": "Processing",
        "country": "Canada",
        "province": "Quebec",
        "city": "Laval",
        "street": "Dawson Lane",
        "postal": "R1P2B8",
        "address": "1234"
    },
    {
        "UPCid": "323456789",
        "state": "Processing",
        "country": "Canada",
        "province": "Quebec",
        "city": "Quebec City",
        "street": "Dawson Lane",
        "postal": "R1P2B8",
        "address": "1234"
    }
]

def add_new_order(order_data,token):
    headers = {
        "Authorization": token
    }
    response = requests.post(f"{seller_api_url}/order", json=order_data, headers=headers)
    if response.status_code == 201:
        print(f"Order added to Seller API: {response.json()}")
        return response.json().get("UPC_ID") 
    else:
        print(f"Failed to add order to Seller API: {response.json()}")
        return None

def add_new_shipment(upc_id, carrier_data, token):
    headers = {
        "Authorization": token
    }
    shipment_data = {
        "UPC_ID": upc_id,
        "state": carrier_data["state"],
        "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "carrier_info": {
            "UPCid": carrier_data["UPCid"],
            "country": carrier_data["country"],
            "province": carrier_data["province"],
            "city": carrier_data["city"],
            "postal": carrier_data["postal"],
            "address": carrier_data["address"]
        }
    }
    response = requests.post(f"{carrier_api_url}/shipment", json=shipment_data, headers=headers)
    if response.status_code == 201:
        print(f"Shipment added to Carrier API: {response.json()}")
    else:
        print(f"Failed to add shipment to Carrier API: {response.json()}")

def update_shipment_status(upc_id, state, token, location_info=None):
    headers = {
        "Authorization": token
    }
    payload = {"state": state, "location_info": location_info}
    response = requests.put(f"{carrier_api_url}/shipment/{upc_id}", json=payload, headers=headers)
    if response.status_code == 200:
        print(f"Shipment {upc_id} updated in Carrier API: {response.json()}")
    else:
        print(f"Failed to update shipment in Carrier API: {response.json()}")

def process_order(order, carrier, topic_order, topic_qr, topic_status):
    token =generate_jwt()
    upc_id = add_new_order(order, token)
    if not upc_id:
        print(f"Failed to add order {order['order_id']} to API; skipping.")
        return
    
    add_new_shipment(upc_id, carrier,token)

    client.publish(topic_order, payload=json.dumps(order))
    print(f"Order {order['order_id']} sent to MQTT topic {topic_order}")

#not supposed to be hard coded
    qrcode_info = {
        "UPCid": carrier["UPCid"],
        "country": carrier["country"],
        "province": carrier["province"],
        "city": carrier["city"],
        "qrcode": "QR_CODE_IMAGE_DATA"  
    }
    client.publish(topic=topic_qr, payload=json.dumps(qrcode_info))
    print(f"QR code for {order['order_id']} sent to MQTT topic {topic_qr}")

    status_update = {
        "order_id": order["order_id"],
        "status": "Processing",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    client.publish(topic=topic_status, payload=json.dumps(status_update))
    print(f"Order {order['order_id']} status published to MQTT as 'Processing'")

    time.sleep(3)
    update_shipment_status(upc_id, "in carrier network", token)
    carrier_status = {"order_id": upc_id, "status": "in carrier network", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    client.publish(topic=topic_status, payload=json.dumps(carrier_status))
    print(f"Order {order['order_id']} status updated to 'in carrier network'")

    time.sleep(3)
    update_shipment_status(upc_id, "in distribution", token, {"postal_code": carrier["postal"], "latitude": carrier["city"], "longitude": carrier["city"]})
    distribution_status = {"order_id": upc_id, "status": "in distribution", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    client.publish(topic=topic_status, payload=json.dumps(distribution_status))
    print(f"Order {order['order_id']} status updated to 'in distribution'")

    time.sleep(3)
    update_shipment_status(upc_id, "delivered", token, {"door_number": carrier["address"], "client_name": order["client_id"]})
    delivered_status = {"order_id": upc_id, "status": "delivered", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    client.publish(topic=topic_status, payload=json.dumps(delivered_status))
    print(f"Order {order['order_id']} status updated to 'delivered'")
    # cam.takePicture()
    print("***SNAP***")
    print(f"proof of delivery has been taken for order {order['order_id']}")
    

threads = []
for i in range(len(orders)):
    thread = threading.Thread(target=process_order, args=(orders[i], carriers[i], topics[i]["order"], topics[i]["qr"], topics[i]["status"]))
    threads.append(thread)
    thread.start()
    time.sleep(5)  

for thread in threads:
    thread.join()

client.loop_stop()
