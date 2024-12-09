import paho.mqtt.client as mqtt
import json
# broker_hostname = "localhost"
# port = 1883

# order_topic = "store/order2"
# qr_topic = "store/qr2"

# Load configuration from config.json
with open('config.json', 'r') as config_file:
    config = json.load(config_file)
    
broker_hostname = config['mqtt']['broker_hostname']
port = config['mqtt']['port']
order_topic = config['mqtt']['order_topic']
qr_topic = config['mqtt']['qr_topic']
username = config['mqtt']['username']
password = config['mqtt']['password']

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
    payload = json.loads(message.payload.decode('utf-8'))
    print(f"Message received on topic {topic}: {payload}")

    if topic == order_topic:
        print("Received new order. Generating QR code...")

        qrcode_info = {
            "UPCid": payload["order_id"], 
            "country": payload.get("country", "Canada"),
            "province": payload.get("province", "Quebec"),
            "city": payload.get("city", "Montreal"),
            "qrcode": "QR_CODE_IMAGE_DATA"  
        }

        # Generate the QR code image
        filename = f"qr_code_{payload['order_id']}.png"
        generate_qr_code(payload, filename)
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