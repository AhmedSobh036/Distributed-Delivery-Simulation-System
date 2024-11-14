import paho.mqtt.client as mqtt
import time
import random
import json
from datetime import datetime
import requests

broker_hostname = "localhost"
port = 1883

seller_api_url = "http://localhost:5000" 
carrier_api_url = "http://localhost:5001"

def add_new_order(order_data):
    response = requests.post(f"{seller_api_url}/order", json=order_data)
    if response.status_code == 201:
        print(f"Order added successfully: {response.json()}")
        return response.json().get("UPC_ID")
    else:
        print(f"Failed to add order: {response.json()}")
        return None

def update_shipment_status(upc_id, state, location_info=None):
    payload = {"state": state, "location_info": location_info}
    response = requests.put(f"{carrier_api_url}/shipment/{upc_id}",json=payload)
    if response.status_code == 200:
        print(f"Shipment {upc_id} updated: {response.json()}")
    else:
        print(f"Failed to update shipment: {response.json()}")

topic_order1 = "store/order1"
topic_qr1 = "store/qr1"
topic_status1 = "store/status1"
topic_order2 = "store/order2"
topic_qr2 = "store/qr2"
topic_status2 = "store/status2"
topic_order3 = "store/order3"
topic_qr3 = "store/qr3"
topic_status3 = "store/status3"

def giveTrueOrFalse():
    return random.choice([True, False])

def on_connect(client, userdata, flags, reason_code, properties):
    print("CONNACK received with code %s." % reason_code)
    if reason_code == 0:
        print("connected")
    else:
        print("could not connect, return code:", reason_code)
        client.disconnect()

client = mqtt.Client(client_id="PublisherClient", callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.username_pw_set(username="ahmed", password="1221")
client.connect(broker_hostname, port, 60)
client.loop_start()

order1 = {
    "client_id": "001",
    "order_id": "001",
    "product": "phone",
    "quantity": 1,
    "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

order2 = {
    "client_id": "002",
    "order_id": "002",
    "product": "Shoes",
    "quantity": 1,
    "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

order3 = {
    "client_id": "003",
    "order_id": "003",
    "product": "Shirt",
    "quantity": 1,
    "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}


sendCarrier1 = {
    "UPCid": "123456789",
    "state": "Processing",
    "country": "Canada",
    "province": "Quebec",
    "city": "Montreal",
    "street": "Dawson Lane",
    "postal": "R1P2B8",
    "address": "1234"
}

sendCarrier2 = {
    "UPCid": "223456789",
    "state": "Processing",
    "country": "Canada",
    "province": "Quebec",
    "city": "Laval",
    "street": "Dawson Lane",
    "postal": "R1P2B8",
    "address": "1234"
}

sendCarrier3 = {
    "UPCid": "323456789",
    "state": "Processing",
    "country": "Canada",
    "province": "Quebec",
    "city": "Quebec City",
    "street": "Dawson Lane",
    "postal": "R1P2B8",
    "address": "1234"
}

client.publish(topic=topic_order1, payload=json.dumps(order1))
print("Order sent to carrier")

client.publish(topic=topic_order2, payload=json.dumps(order2))
print("Order sent to carrier")

client.publish(topic=topic_order3, payload=json.dumps(order3))
print("Order sent to carrier")

qrcode_info1 = {
    "UPCid": sendCarrier1["UPCid"],
    "country": sendCarrier1["country"],
    "province": sendCarrier1["province"],
    "city": sendCarrier1["city"],
    "qrcode": "QR_CODE_IMAGE_DATA"  # Simulated QR code
}

qrcode_info2 = {
    "UPCid": sendCarrier2["UPCid"],
    "country": sendCarrier2["country"],
    "province": sendCarrier2["province"],
    "city": sendCarrier2["city"],
    "qrcode": "QR_CODE_IMAGE_DATA"  # Simulated QR code
}

qrcode_info3 = {
    "UPCid": sendCarrier3["UPCid"],
    "country": sendCarrier3["country"],
    "province": sendCarrier3["province"],
    "city": sendCarrier3["city"],
    "qrcode": "QR_CODE_IMAGE_DATA"  # Simulated QR code
}
time.sleep(5)

client.publish(topic=topic_qr1, payload=json.dumps(qrcode_info1))
print("QR code sent back to seller")

client.publish(topic=topic_qr2, payload=json.dumps(qrcode_info2))
print("QR code sent back to seller")

client.publish(topic=topic_qr3, payload=json.dumps(qrcode_info3))
print("QR code sent back to seller")

status_update1 = {
    "order_id": order1["order_id"],
    "status": "Processing",
    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
}

status_update2 = {
    "order_id": order2["order_id"],
    "status": "Processing",
    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

status_update3 = {
    "order_id": order3["order_id"],
    "status": "Processing",
    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}


client.publish(topic=topic_status1, payload=json.dumps(status_update1))
print("Order status updated")

client.publish(topic=topic_status2, payload=json.dumps(status_update2))
print("Order status updated")

client.publish(topic=topic_status3, payload=json.dumps(status_update3))
print("Order status updated")

time.sleep(3)

status_update1["status"] = "Delivered"
client.publish(topic=topic_status1, payload=json.dumps(status_update1))
print("Order status updated to delivered")

status_update2["status"] = "Delivered"
client.publish(topic=topic_status2, payload=json.dumps(status_update2))
print("Order status updated to delivered")

status_update3["status"] = "Delivered"
client.publish(topic=topic_status3, payload=json.dumps(status_update3))
print("Order status updated to delivered")

try:
    while True:
        pass
finally:
    client.loop_stop()