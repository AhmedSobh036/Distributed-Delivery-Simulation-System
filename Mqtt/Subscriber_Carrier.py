import paho.mqtt.client as mqtt
import json
from security.security_utils import decrypt, generate_key_pair

# Load configuration from config.json
with open('Mqtt/config.json', 'r') as config_file:
    config = json.load(config_file)

broker_hostname = config['mqtt']['broker_hostname']
port = config['mqtt']['port']
order_topic = config['mqtt']['order_topic']
qr_topic = config['mqtt']['qr_topic']
username = config['mqtt']['username']
password = config['mqtt']['password']

# Generate key pair for carrier
carrier_private_key, carrier_public_key = generate_key_pair()

def on_connect(client, userdata, flags, reason_code, properties=None):
    print("CONNACK received with code %s." % reason_code)
    if reason_code == 0:
        print("Connected to MQTT broker")
        client.subscribe(order_topic) 
    else:
        print("Could not connect, return code:", reason_code)
        client.disconnect()

def on_message(client, userdata, message):
    topic = message.topic
    payload = message.payload

    # Decrypt the payload
    decrypted_payload = decrypt(payload, carrier_private_key)
    payload_data = json.loads(decrypted_payload.decode('utf-8'))

    print(f"Message received on topic {topic}: {payload_data}")

    if topic == order_topic:
        print("Received new order. Generating QR code...")

        qrcode_info = {
            "UPCid": payload_data["order_id"], 
            "country": payload_data.get("country", "Canada"),
            "province": payload_data.get("province", "Quebec"),
            "city": payload_data.get("city", "Montreal"),
            "qrcode": "QR_CODE_IMAGE_DATA"  
        }

        # Generate the QR code image
        filename = f"qr_code_{payload_data['order_id']}.png"
        generate_qr_code(payload_data, filename)
        print(f"QR code generated and saved as {filename}")

        # Send the QR code back to the publisher
        client.publish(topic=qr_topic, payload=json.dumps(qrcode_info))
        print("QR code sent back to publisher")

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