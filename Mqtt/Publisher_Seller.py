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

# For simplicity, a random boolean to simulate different states
def giveTrueOrFalse():
    return random.choice([True, False])

# Connect function
def on_connect(client, userdata, flags, reason_code, properties):
    print("CONNACK received with code %s." % reason_code)
    if reason_code == 0:
        print("connected")
    else:
        print("could not connect, return code:", reason_code)
        client.disconnect()

client = mqtt.Client(client_id="PublisherClient", callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.username_pw_set(username="user_name", password="password1")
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

# Publish order to the store/order topic
client.publish(topic=topic_order, payload=json.dumps(order))
print("Order sent to carrier")

# Simulate carrier generating QR code and sending it back
qrcode_info = {
    "UPCid": sendCarrier["UPCid"],
    "country": sendCarrier["country"],
    "province": sendCarrier["province"],
    "city": sendCarrier["city"],
    "qrcode": "QR_CODE_IMAGE_DATA"  # Simulated QR code
}

client.publish(topic=topic_qr, payload=json.dumps(qrcode_info))
print("QR code sent back to seller")

# Simulate updating status
status_update = {
    "order_id": order["order_id"],
    "status": "Processing",
    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

client.publish(topic=topic_status, payload=json.dumps(status_update))
print("Order status updated")

time.sleep(3)

# Final order status update
status_update["status"] = "Delivered"
client.publish(topic=topic_status, payload=json.dumps(status_update))
print("Order status updated to delivered")

client.loop_stop()