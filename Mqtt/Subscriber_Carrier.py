import paho.mqtt.client as mqtt
import json
from QRGenerator import generate_qr_code

broker_hostname = "localhost"
port = 1883
topic_order = "store/order2"
topic_qr = "store/qr2"

def on_connect(client, userdata, flags, reason_code, properties):
    print("CONNACK received with code %s." % reason_code)
    if reason_code == 0:
        print("connected")
        client.subscribe(topic_order)  # Subscribe to the order topic to receive orders
    else:
        print("could not connect, return code:", reason_code)
        client.disconnect()

def on_message(client, userdata, message):
    topic = message.topic
    payload = json.loads(message.payload.decode('utf-8'))
    print(f"Message received on topic {topic}: {payload}")

    if topic == topic_order:
        # Simulate generating a QR code based on the order details
        print("Received new order. Generating QR code...")

        qrcode_info = {
            "UPCid": payload["order_id"],  # Using order_id as UPC ID for simplicity
            "country": "Canada",
            "province": "Quebec",
            "city": "Montreal",
            "qrcode": "QR_CODE_IMAGE_DATA"  # Simulated QR code
        }

        # Generate the QR code image
        filename = f"qr_code_{payload['order_id']}.png"
        generate_qr_code(payload, filename)
        print(f"QR code generated and saved as {filename}")

        # Send the QR code back to the publisher
        client.publish(topic=topic_qr, payload=json.dumps(qrcode_info))
        print("QR code sent back to publisher")

client = mqtt.Client(client_id="CarrierClient", callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.username_pw_set(username="ahmed", password="1221")
client.connect(broker_hostname, port, 60)
client.loop_start()

try:
    while True:
        pass
finally:
    client.loop_stop()