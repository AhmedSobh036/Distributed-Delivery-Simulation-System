import paho.mqtt.client as mqtt
import json

broker_hostname = "localhost"
port = 1883

# List of topics to subscribe to for each order
topics = [
    "store/order1", "store/qr1", "store/status1",
    "store/order2", "store/qr2", "store/status2",
    "store/order3", "store/qr3", "store/status3"
]

def on_connect(client, userdata, flags, reason_code, properties=None):
    print("CONNACK received with code %s." % reason_code)
    if reason_code == 0:
        print("Connected to MQTT broker")
        # Subscribe to all order, QR, and status topics
        for topic in topics:
            client.subscribe(topic)
    else:
        print("Could not connect, return code:", reason_code)
        client.disconnect()

def on_message(client, userdata, message):
    topic = message.topic
    payload = json.loads(message.payload.decode('utf-8'))
    print(f"Message received on topic {topic}: {payload}")
    
    if "order" in topic:
        print("New order received")
        # Handle the order message here
    elif "qr" in topic:
        print("QR code received")
        # Handle the QR code message here
    elif "status" in topic:
        print("Order status update received")
        # Handle the status update message here

client = mqtt.Client(client_id="SubscriberClient")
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
