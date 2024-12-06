import paho.mqtt.client as mqtt
import time
import json
import requests
from datetime import datetime
import threading
from security.security_utils import encrypt, decrypt, deserialize_public_key

# Load configuration from config.json
with open('config.json', 'r') as config_file:
    config = json.load(config_file)

broker_hostname = config['mqtt']['broker_hostname']
port = config['mqtt']['port']
topics = [
    {"order": "store/order1", "qr": "store/qr1", "status": "store/status1"},
    {"order": "store/order2", "qr": "store/qr2", "status": "store/status2"},
    {"order": "store/order3", "qr": "store/qr3", "status": "store/status3"}
]
username = config['mqtt']['username']
password = config['mqtt']['password']

seller_api_url = config['api']['seller_api_url']
carrier_api_url = config['api']['carrier_api_url']

client = mqtt.Client(client_id="PublisherClient")

# Load public keys for encryption
with open('seller_public_key.pem', 'rb') as key_file:
    seller_public_key = deserialize_public_key(key_file.read())

with open('carrier_public_key.pem', 'rb') as key_file:
    carrier_public_key = deserialize_public_key(key_file.read())

# Example function to publish an encrypted message
def publish_encrypted_message(topic, message, public_key):
    encrypted_message = encrypt(message.encode('utf-8'), public_key)
    client.publish(topic, encrypted_message)

# Example usage
order_data = json.dumps({
    "client_id": "001",
    "order_id": "001",
    "product": "Phone",
    "quantity": 1,
    "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
})

publish_encrypted_message(topics[0]['order'], order_data, seller_public_key)