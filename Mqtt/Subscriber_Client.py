import paho.mqtt.client as mqtt
import json
from security.security_utils import load_public_key, verify_signature

# Load configuration from config.json
with open('config.json', 'r') as config_file:
    config = json.load(config_file)

broker_hostname = config['mqtt']['broker_hostname']
port = config['mqtt']['port']
topics = [
    "store/order1", "store/qr1", "store/status1",
    "store/order2", "store/qr2", "store/status2",
    "store/order3", "store/qr3", "store/status3",
    "store/public_keys"
]
username = config['mqtt']['username']
password = config['mqtt']['password']

def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected to MQTT broker")
    for topic in topics:
        client.subscribe(topic)

def on_message(client, userdata, message):
    topic = message.topic
    payload = json.loads(message.payload.decode('utf-8'))
    print(f"Message received on topic {topic}: {payload}")

    if topic == "store/public_keys":
        public_key_data = payload["public_key"].encode('utf-8')
        client_id = payload["client_id"]
        with open(f"{client_id}_public_key.pem", "wb") as key_file:
            key_file.write(public_key_data)
        print(f"Received and saved public key from {client_id}")
    else:
        signature = bytes.fromhex(payload.pop("signature"))
        public_key = load_public_key(f"{payload['client_id']}_public_key.pem")
        if verify_signature(json.dumps(payload).encode('utf-8'), signature, public_key):
            print(f"Verified message from {payload['client_id']}: {payload}")
            if "order" in topic:
                print("New order received")
            elif "qr" in topic:
                print("QR code received")
            elif "status" in topic:
                print("Order status update received")
        else:
            print(f"Failed to verify message from {payload['client_id']}")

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