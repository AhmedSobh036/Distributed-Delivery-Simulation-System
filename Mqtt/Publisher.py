# Anthony Reale
# 2136381
# october 21 2024
#Drone publisher – Description: This program asignes the drones and updates their status
#run drone-publisher second


import paho.mqtt.client as mqtt 
import time
import random
import sys
import json
from datetime import datetime

broker_hostname = "localhost"
port = 1883 
rand=random.randint(1,2)

def giveTrueOrFalse():
    rand=random.randint(1,2)
    if rand==1:
        return True
    else:
        return False

def on_connect(client, userdata, flags, reason_code, properties):
    print("CONNACK received with code %s." % reason_code)
    if not reason_code.is_failure:
        print("connected")
    else:
        print("could not connect, return code:", reason_code)
        client.disconnect()
    
# def on_connect(client, userdata, flags, reason_code, properties):
#     print("CONNACK received with code %s." % reason_code)
#     if reason_code == 0:
#         print("connected")
#     else:
#         print("could not connect, return code:", reason_code)
#         if reason_code!=0:
#             client.loop_stop()
#             sys.exit()
                
client = mqtt.Client(client_id="Client1", callback_api_version=mqtt.CallbackAPIVersion.VERSION2, userdata=None)
client.on_connect = on_connect

# change with your user and password auth
client.username_pw_set(username="user_name", password="password1")
code =client.connect(broker_hostname, port,60 )
#client.loop_forever()
client.loop_start()

order = {
        "client_id": "001",
        "order_id": "001",
        "product": "phone",
        "quantity": 1,
        # "UPCid": "123456789",
        # "state": "Processing",
        # "location": "Warehouse A",
        "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
sendCarrier = {
        "UPCid":"123456789",
        "state": "Processing",
        "country": "Canada",
        "province": "Quebec",
        "city": "Montreal",
        "street": "Dawson Lane",
        "postal":"R1P2B8",
        "address": "1234"
    }

topic = "DeliveryStatus"
atPickup=False
inDelivery=False
atDropoff=False

try:
    while (atPickup==False or inDelivery==False or atDropoff==False):
        time.sleep(3)
        the_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")        
        

        if (atPickup==False and inDelivery==False and atDropoff==False):
            
            atPickup=giveTrueOrFalse()
            if atPickup:
                print("In Transit")
                message = {
                "UPCid":"123456789",
                "country": "Canada",
                "province": "Quebec",
                "city": "Montreal",
                "order_state": "In Transit",
                "timestamp": the_timestamp
                }
            else:
                print("Processing")
                message = {
                "UPCid":"123456789",
                "country": "Canada",
                "province": "Quebec",
                "city": "Montreal",
                "order_state": "Processing",
                "timestamp": the_timestamp
                }
        elif (atPickup==True and inDelivery==False and atDropoff==False):
            inDelivery=giveTrueOrFalse()
            if inDelivery:
                print("Out for Delivery")
                message = {
                "UPCid":"123456789",
                "country": "Canada",
                "province": "Quebec",
                "city": "Montreal",
                "order_state": "Out for Delivery",
                "timestamp": the_timestamp
                }
            else:
                print("In Transit")
                message = {
                "UPCid":"123456789",
                "country": "Canada",
                "province": "Quebec",
                "city": "Montreal",
                "order_state": "In Transit",
                "timestamp": the_timestamp
                }
        elif (atPickup==True and inDelivery==True and atDropoff==False):
            atDropoff=giveTrueOrFalse()
            if atDropoff:
                print("package arrived at the Drop Off Address")
                print("package delivered")
                message = {
                "UPCid":"123456789",
                "country": "Canada",
                "province": "Quebec",
                "city": "Montreal",
                "order_state": "package delivered",
                "timestamp": the_timestamp
                }
            else:
                print("Out for Delivery")
                message = {
                "UPCid":"123456789",
                "country": "Canada",
                "province": "Quebec",
                "city": "Montreal",
                "order_state": "Out for Delivery",
                "timestamp": the_timestamp
                }

        result = client.publish(topic=topic, payload=json.dumps(message))
        status=result[0]

        if status == 0:
            print(f"Message published to topic: {topic}")
        else:
            print(f"Failed to publish message to topic: {topic}")
            client.loop_stop()
finally:
    print("Status: Delivery Completed")
    print("Drone On Route to hq")
    message = {
    "order_uid": 123,
    "order_state": "Completed",
    "timestamp": the_timestamp,
    "POD": "url_new_picture"
    }
    result = client.publish(topic=topic, payload=json.dumps(message))
    status=result[0]

    if status == 0:
        print(f"Message published to topic: {topic}")
    else:
        print(f"Failed to publish message to topic: {topic}")
        client.loop_stop()
    client.loop_stop()