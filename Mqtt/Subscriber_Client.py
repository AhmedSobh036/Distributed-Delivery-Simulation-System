import paho.mqtt.client as mqtt
import json

broker_hostname = "localhost"
port = 1883

def on_connect(client, userdata, flags, reason_code, properties):
    print("CONNACK received with code %s." % reason_code)
    if reason_code == 0:
        print("connected")
        client.subscribe("store/order")
        client.subscribe("store/qr")
        client.subscribe("store/status")
    else:
        print("could not connect, return code:", reason_code)
        client.disconnect()

def on_message(client, userdata, message):
    topic = message.topic
    payload = json.loads(message.payload.decode('utf-8'))
    print(f"Message received on topic {topic}: {payload}")
    
    if topic == "store/order":
        print("New order received")
        print(payload)  # Handle the order message here

    elif topic == "store/qr":
        print("QR code received")
        print(payload)  # Handle the QR code here

    elif topic == "store/status":
        print("Order status update received")
        print(payload)  # Handle the status update here

client = mqtt.Client(client_id="SubscriberClient", callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.username_pw_set(username="user_name", password="password1")
client.connect(broker_hostname, port, 60)
client.loop_start()

# Run the subscriber indefinitely
try:
    while True:
        pass
finally:
    client.loop_stop()