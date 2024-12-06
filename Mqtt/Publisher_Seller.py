import paho.mqtt.client as mqtt
import time
import json
import requests
from datetime import datetime
import threading
from security.security_utils import encrypt, decrypt, deserialize_public_key, generate_key_pair

# Load configuration from config.json
with open('Mqtt/config.json', 'r') as config_file:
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

# Generate key pairs for seller, carrier, and client
seller_private_key, seller_public_key = generate_key_pair()
carrier_private_key, carrier_public_key = generate_key_pair()
client_private_key, client_public_key = generate_key_pair()

def add_new_order(order_data):
    response = requests.post(f"{seller_api_url}/order", json=order_data)
    if response.status_code == 201:
        print(f"Order added to Seller API: {response.json()}")
        return response.json().get("UPC_ID") 
    else:
        print(f"Failed to add order to Seller API: {response.json()}")
        return None

def add_new_shipment(upc_id, carrier_data):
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
    response = requests.post(f"{carrier_api_url}/shipment", json=shipment_data)
    if response.status_code == 201:
        print(f"Shipment added to Carrier API: {response.json()}")
    else:
        print(f"Failed to add shipment to Carrier API: {response.json()}")

def update_shipment_status(upc_id, state, location_info=None):
    payload = {"state": state, "location_info": location_info}
    response = requests.put(f"{carrier_api_url}/shipment/{upc_id}", json=payload)
    if response.status_code == 200:
        print(f"Shipment {upc_id} updated in Carrier API: {response.json()}")
    else:
        print(f"Failed to update shipment in Carrier API: {response.json()}")

def process_order(order, carrier, topic_order, topic_qr, topic_status):
    upc_id = add_new_order(order)
    if not upc_id:
        print(f"Failed to add order {order['order_id']} to API; skipping.")
        return
    
    add_new_shipment(upc_id, carrier)

    # Encrypt order data
    encrypted_order = encrypt(json.dumps(order).encode(), carrier_public_key)
    client.publish(topic=topic_order, payload=encrypted_order)
    print(f"Order {order['order_id']} sent to MQTT topic {topic_order}")

    qrcode_info = {
        "UPCid": carrier["UPCid"],
        "country": carrier["country"],
        "province": carrier["province"],
        "city": carrier["city"],
        "qrcode": "QR_CODE_IMAGE_DATA"  
    }
    encrypted_qrcode_info = encrypt(json.dumps(qrcode_info).encode(), client_public_key)
    client.publish(topic=topic_qr, payload=encrypted_qrcode_info)
    print(f"QR code for {order['order_id']} sent to MQTT topic {topic_qr}")

    status_update = {
        "order_id": order["order_id"],
        "status": "Processing",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    encrypted_status_update = encrypt(json.dumps(status_update).encode(), client_public_key)
    client.publish(topic=topic_status, payload=encrypted_status_update)
    print(f"Order {order['order_id']} status published to MQTT as 'Processing'")

    time.sleep(3)
    update_shipment_status(upc_id, "in carrier network")
    carrier_status = {"order_id": upc_id, "status": "in carrier network", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    encrypted_carrier_status = encrypt(json.dumps(carrier_status).encode(), client_public_key)
    client.publish(topic=topic_status, payload=encrypted_carrier_status)
    print(f"Order {order['order_id']} status updated to 'in carrier network'")

    time.sleep(3)
    update_shipment_status(upc_id, "in distribution", {"postal_code": carrier["postal"], "latitude": carrier["city"], "longitude": carrier["city"]})
    distribution_status = {"order_id": upc_id, "status": "in distribution", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    encrypted_distribution_status = encrypt(json.dumps(distribution_status).encode(), client_public_key)
    client.publish(topic=topic_status, payload=encrypted_distribution_status)
    print(f"Order {order['order_id']} status updated to 'in distribution'")

    time.sleep(3)
    update_shipment_status(upc_id, "delivered", {"door_number": carrier["address"], "client_name": order["client_id"]})
    delivered_status = {"order_id": upc_id, "status": "delivered", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    encrypted_delivered_status = encrypt(json.dumps(delivered_status).encode(), client_public_key)
    client.publish(topic=topic_status, payload=encrypted_delivered_status)
    print(f"Order {order['order_id']} status updated to 'delivered'")

client = mqtt.Client(client_id="PublisherClient")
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

threads = []
for i in range(len(orders)):
    thread = threading.Thread(target=process_order, args=(orders[i], carriers[i], topics[i]["order"], topics[i]["qr"], topics[i]["status"]))
    threads.append(thread)
    thread.start()
    time.sleep(5)  

for thread in threads:
    thread.join()

client.loop_stop()