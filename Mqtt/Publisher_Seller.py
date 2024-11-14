import paho.mqtt.client as mqtt
import time
import random
import json
from datetime import datetime

broker_hostname = "localhost"
port = 1883
topic_order = "store/order"
topic_qr = "store/qr"
topic_status = "store/status"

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

order = {
    "client_id": "001",
    "order_id": "001",
    "product": "phone",
    "quantity": 1,
    "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

sendCarrier = {
    "UPCid": "123456789",
    "state": "Processing",
    "country": "Canada",
    "province": "Quebec",
    "city": "Montreal",
    "street": "Dawson Lane",
    "postal": "R1P2B8",
    "address": "1234"
}

client.publish(topic=topic_order, payload=json.dumps(order))
print("Order sent to carrier")

qrcode_info = {
    "UPCid": sendCarrier["UPCid"],
    "country": sendCarrier["country"],
    "province": sendCarrier["province"],
    "city": sendCarrier["city"],
    "qrcode": "QR_CODE_IMAGE_DATA"  # Simulated QR code
}
time.sleep(5)

client.publish(topic=topic_qr, payload=json.dumps(qrcode_info))
print("QR code sent back to seller")

status_update = {
    "order_id": order["order_id"],
    "status": "Processing",
    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

client.publish(topic=topic_status, payload=json.dumps(status_update))
print("Order status updated")

time.sleep(3)

status_update["status"] = "Delivered"
client.publish(topic=topic_status, payload=json.dumps(status_update))
print("Order status updated to delivered")

try:
    while True:
        pass
finally:
    client.loop_stop()