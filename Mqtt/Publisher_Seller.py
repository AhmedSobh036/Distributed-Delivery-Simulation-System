import paho.mqtt.client as mqtt
import time
import json
import requests
from datetime import datetime
import threading
from cryptography.hazmat.primitives import serialization
from security.security_utils import generate_key_pair, sign_message, save_key
# from camera.qr_reader_module import QRReader
# from camera.camera import takePicture
from jwt_module import generate_jwt

# qr_reader = QRReader()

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

# Load or generate keys
private_key, public_key = generate_key_pair()
save_key(private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.TraditionalOpenSSL,
    encryption_algorithm=serialization.NoEncryption()
), "private_key.pem")
save_key(public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
), "public_key.pem")

client = mqtt.Client(client_id="Client1", callback_api_version=mqtt.CallbackAPIVersion.VERSION2, userdata=None)

def on_connect(client, userdata, flags, reason_code, properties):
    print("CONNACK received with code %s." % reason_code)
    if not reason_code.is_failure:
        print("connected")
    else:
        print("could not connect, return code:", reason_code)
        client.disconnect()
        
client.on_connect = on_connect
client.username_pw_set(username=username, password=password)
client.connect(broker_hostname, port, 60)
client.loop_start()

# Publish public key as the first message
public_key_payload = {
    "client_id": "PublisherClient",
    "public_key": public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')
}
client.publish(topic="store/public_keys", payload=json.dumps(public_key_payload))

time.sleep(3)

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

def add_new_order(order_data, token):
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
    
    print("Please scan the QR code to add the shipment to the Carrier API no upc")
    # qrData = qr_reader.start_scanning()
    # time.sleep(3)
    # print(qrData)
    qrData = f"{carrier_api_url}/shipment"
    
    # qr data should look like this: http://localhost:5001/shipment
    response = requests.post(qrData, json=shipment_data, headers=headers)
    if response.status_code == 201:
        print(f"Shipment added to Carrier API: {response.json()}")
    else:
        print(f"Failed to add shipment to Carrier API: {response.json()}")

def update_shipment_status(upc_id, state, token, location_info=None):
    headers = {
        "Authorization": token
    }
    payload = {"state": state, "location_info": location_info}
    
    print("Please scan the QR code to update the shipment status in the Carrier API")
    # qrData = qr_reader.start_scanning()
    # print(qrData)
    qrData = f"{carrier_api_url}/shipment/{upc_id}"
    
    # qr data example: http://localhost:5001/shipment/1
    response = requests.put(qrData, json=payload, headers=headers)
    
    if response.status_code == 200:
        print(f"Shipment {upc_id} updated in Carrier API: {response.json()}")
    else:
        print(f"Failed to update shipment in Carrier API: {response.json()}")

def process_order(order, carrier, topic_order, topic_qr, topic_status):
    token = generate_jwt()
    upc_id = add_new_order(order, token)
    if not upc_id:
        print(f"Failed to add order {order['order_id']} to API; skipping.")
        return
    
    add_new_shipment(upc_id, carrier, token)

    order_payload = json.dumps(order).encode('utf-8')
    order_signature = sign_message(order_payload, private_key)
    order_payload = json.loads(order_payload)
    order_payload["signature"] = order_signature.hex()
    client.publish(topic=topic_order, payload=json.dumps(order_payload))
    print(f"Order {order['order_id']} sent to MQTT topic {topic_order}")

    info = {
        "UPCid": carrier["UPCid"],
        "country": carrier["country"],
        "province": carrier["province"],
        "city": carrier["city"],
        "qrcode": "QR_CODE_IMAGE_DATA"
    }
    qrcode_payload = json.dumps(info).encode('utf-8')
    qrcode_signature = sign_message(qrcode_payload, private_key)
    qrcode_payload = json.loads(qrcode_payload)
    qrcode_payload["signature"] = qrcode_signature.hex()
    client.publish(topic=topic_qr, payload=json.dumps(qrcode_payload))
    print(f"QR code for {order['order_id']} sent to MQTT topic {topic_qr}")

    status_update = {
        "order_id": order["order_id"],
        "status": "Processing",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "client_id": "PublisherClient"
    }
    status_payload = json.dumps(status_update).encode('utf-8')
    status_signature = sign_message(status_payload, private_key)
    status_payload = json.loads(status_payload)
    status_payload["signature"] = status_signature.hex()
    client.publish(topic=topic_status, payload=json.dumps(status_payload))
    print(f"Order {order['order_id']} status published to MQTT as 'Processing'")

    time.sleep(3)
    update_shipment_status(upc_id, "in carrier network", token)
    carrier_status = {"order_id": upc_id, "status": "in carrier network", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    carrier_payload = json.dumps(carrier_status).encode('utf-8')
    carrier_signature = sign_message(carrier_payload, private_key)
    carrier_payload = json.loads(carrier_payload)
    carrier_payload["signature"] = carrier_signature.hex()
    client.publish(topic=topic_status, payload=json.dumps(carrier_payload))
    print(f"Order {order['order_id']} status updated to 'in carrier network'")

    time.sleep(3)
    update_shipment_status(upc_id, "in distribution", token, {"postal_code": carrier["postal"], "latitude": carrier["city"], "longitude": carrier["city"]})
    distribution_status = {"order_id": upc_id, "status": "in distribution", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    distribution_payload = json.dumps(distribution_status).encode('utf-8')
    distribution_signature = sign_message(distribution_payload, private_key)
    distribution_payload = json.loads(distribution_payload)
    distribution_payload["signature"] = distribution_signature.hex()
    client.publish(topic=topic_status, payload=json.dumps(distribution_payload))
    print(f"Order {order['order_id']} status updated to 'in distribution'")

    time.sleep(3)
    update_shipment_status(upc_id, "delivered", token, {"door_number": carrier["address"], "client_name": order["client_id"]})
    delivered_status = {"order_id": upc_id, "status": "delivered", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    delivered_payload = json.dumps(delivered_status).encode('utf-8')
    delivered_signature = sign_message(delivered_payload, private_key)
    delivered_payload = json.loads(delivered_payload)
    delivered_payload["signature"] = delivered_signature.hex()
    client.publish(topic=topic_status, payload=json.dumps(delivered_payload))
    print(f"Order {order['order_id']} status updated to 'delivered'")

    # Trigger the camera to take a picture for proof of delivery
    # image_data = takePicture()
    print("***SNAP***")
    print(f"Proof of delivery has been taken for order {order['order_id']}")

    # Publish the proof of delivery message
    proof_payload = {
        "order_id": order["order_id"],
        "status": "delivered",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "client_id": order["client_id"],
        "door_number": carrier["address"],
        # "proof_of_delivery": image_data
    }
    proof_payload = json.dumps(proof_payload).encode('utf-8')
    proof_signature = sign_message(proof_payload, private_key)
    proof_payload = json.loads(proof_payload)
    proof_payload["signature"] = proof_signature.hex()
    client.publish(topic=topic_status, payload=json.dumps(proof_payload))
    print(f"Proof of delivery for order {order['order_id']} published to MQTT")

threads = []
for i in range(len(orders)):
    thread = threading.Thread(target=process_order, args=(orders[i], carriers[i], topics[i]["order"], topics[i]["qr"], topics[i]["status"]))
    threads.append(thread)
    thread.start()
    time.sleep(5)

for thread in threads:
    thread.join()

client.loop_stop()