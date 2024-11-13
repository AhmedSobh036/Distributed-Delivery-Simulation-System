# Anthony Reale
# 2136381
# october 21 2024
#Drone subscriber – Description: This program updates the the client where their package is, and the state of the drone
#run drone-subscriber first


import paho.mqtt.client as mqtt
import time

# def on_connect(client, userdata, flags, return_code, properties):
#     if return_code == 0:
#         print("connected")
#         client.subscribe("Test")
#     else:
#         print("could not connect, return code:", return_code)
topic="DeliveryStatus"+upcid
def on_connect(client, userdata, flags, return_code, properties):
    if return_code == 0:
        print("connected")
        client.subscribe("")
    else:
        print("could not connect, return code:", return_code)


def on_message(client, userdata, message):
    print("Received message: " ,str(message.payload.decode("utf-8")))


broker_hostname ="localhost"
port = 1883 

client = mqtt.Client(client_id="Client2", callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
# change with your user and password auth
client.username_pw_set(username="user_name", password="password1")
client.on_connect=on_connect
client.on_message=on_message

client.connect(broker_hostname, port) 
client.loop_start()

try:
    time.sleep(30)
finally:
    client.loop_stop()