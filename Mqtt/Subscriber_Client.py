import paho.mqtt.client as mqtt
import json
from security.security_utils import decrypt, generate_key_pair

# Load configuration from config.json
with open('Mqtt/config.json', 'r') as config_file:
    config = json.load(config_file)

broker_hostname = config['mqtt']['broker_hostname']
port = config['mqtt']['port']
topics = [
    "store/order1", "store/qr1", "store/status1",
    "store/order2", "store/qr2", "store/status2",
    "store/order3", "store/qr3", "store/status3"
]
username = config['mqtt']['username']
password = config['mqtt']['password']

# Generate key pair for client
client_private_key, client_public_key = generate_key_pair()

def on_connect(client, userdata, flags, reason_code, properties=None):
    print("CONNACK received with code %s." % reason_code)
    if reason_code == 0:
        print("Connected to MQTT broker")
        for topic in topics:
            client.subscribe(topic)
    else:
        print("Could not connect, return code:", reason_code)
        client.disconnect()

def on_message(client, userdata, message):
    topic = message.topic
    payload = message.payload

    # Decrypt the payload
    decrypted_payload = decrypt(payload, client_private_key)
    payload_data = json.loads(decrypted_payload.decode('utf-8'))

    print(f"Message received on topic {topic}: {payload_data}")
    
    if "order" in topic:
        print("New order received")
    elif "qr" in topic:
        print("QR code received")
    elif "status" in topic:
        print("Order status update received")

client = mqtt.Client(client_id="SubscriberClient")
client.on_connect = on_connect
client.on_message = on_message
client.username_pw_set(username=username, password=password)
client.connect(broker_hostname, port, 60)
client.loop_start()

try:
    while True:
        pass
finally:
    client.loop_stop()