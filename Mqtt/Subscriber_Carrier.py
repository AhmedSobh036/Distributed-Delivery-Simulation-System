import paho.mqtt.client as mqtt
import json
from security.security_utils import load_public_key, verify_signature

# Load configuration from config.json
with open('config.json', 'r') as config_file:
    config = json.load(config_file)

with open('config.json', 'r') as config_file:
    config = json.load(config_file)
    
broker_hostname = config['mqtt']['broker_hostname']
port = config['mqtt']['port']
order_topic = config['mqtt']['order_topic']
qr_topic = config['mqtt']['qr_topic']
username = config['mqtt']['username']
password = config['mqtt']['password']

def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected to MQTT broker")
    client.subscribe(order_topic)
    client.subscribe("store/public_keys")

def on_message(client, userdata, message):
    topic = message.topic
    payload = json.loads(message.payload.decode('utf-8'))
    print(f"Message received on topic {topic}: {payload}")

    if topic == "store/public_keys":
        public_key_data = payload["public_key"].encode('utf-8')
        with open(f"public_key.pem", "wb") as key_file:
            key_file.write(public_key_data)
        print(f"Received and saved public key")
    else:
        signature = bytes.fromhex(payload.pop("signature"))
        public_key = load_public_key(f"public_key.pem")
        if verify_signature(json.dumps(payload).encode('utf-8'), signature, public_key):
            print(f"Verified message {payload}")
            if topic == order_topic:
                print("Received new order. Generating QR code...")
                qrcode_info = {
                    "UPCid": payload["order_id"],
                    "country": payload.get("country", "Canada"),
                    "province": payload.get("province", "Quebec"),
                    "city": payload.get("city", "Montreal"),
                    "qrcode": "QR_CODE_IMAGE_DATA"
                }
                filename = f"qr_code_{payload['order_id']}.png"
                print(f"QR code generated and saved as {filename}")
                client.publish(topic=qr_topic, payload=json.dumps(qrcode_info))
                print("QR code sent back to publisher")
        else:
            print(f"Failed to verify message from {payload['client_id']}")

client = mqtt.Client(client_id="CarrierClient")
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