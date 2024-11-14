import paho.mqtt.client as mqtt
import json

broker_hostname = "localhost"
port = 1883

# Topics for orders and QR codes to listen for
order_topic = "store/order2"
qr_topic = "store/qr2"

def on_connect(client, userdata, flags, reason_code, properties=None):
    print("CONNACK received with code %s." % reason_code)
    if reason_code == 0:
        print("Connected to MQTT broker")
        client.subscribe(order_topic)  # Subscribe to the order topic
    else:
        print("Could not connect, return code:", reason_code)
        client.disconnect()

def on_message(client, userdata, message):
    topic = message.topic
    payload = json.loads(message.payload.decode('utf-8'))
    print(f"Message received on topic {topic}: {payload}")

    if topic == order_topic:
        # Simulate generating a QR code based on the order details
        print("Received new order. Generating QR code...")

        qrcode_info = {
            "UPCid": payload["order_id"],  # Using order_id as UPC ID for simplicity
            "country": payload.get("country", "Canada"),
            "province": payload.get("province", "Quebec"),
            "city": payload.get("city", "Montreal"),
            "qrcode": "QR_CODE_IMAGE_DATA"  # Simulated QR code
        }

        # Publish the QR code to the corresponding qr topic
        client.publish(topic=qr_topic, payload=json.dumps(qrcode_info))
        print("QR code sent back to publisher")

client = mqtt.Client(client_id="CarrierClient")
client.on_connect = on_connect
client.on_message = on_message
client.username_pw_set(username="ahmed", password="1221")
client.connect(broker_hostname, port, 60)
client.loop_start()

# Run the subscriber indefinitely
try:
    while True:
        pass
finally:
    client.loop_stop()
