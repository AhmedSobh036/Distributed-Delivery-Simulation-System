import socket
from threading import Thread
from jwt_module import validate_jwt
from datetime import datetime

clients = {"buyer": None, "carrier": None}  # Keep track of connected clients

def server_program():
    host = socket.gethostname()
    port = 15789

    server_socket = socket.socket()
    server_socket.bind((host, port))
    server_socket.listen(2)  # Allow connections from both buyer and carrier
    print("Server is listening for clients...")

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
    print(f"order: {order}")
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
    

    while True:
        client, address = server_socket.accept()
        client_thread = Thread(target=handle_carrier_client, args=(client, address,sendCarrier), daemon=True)
        client_thread.start()

def handle_carrier_client(client, address,carrierInfo):
    try:
        client.send("Connected to server".encode())
        jwt_token = client.recv(1024).decode("utf-8")
        if not validate_jwt(jwt_token):
            client.send("Invalid JWT".encode())
            client.close()
            return
        

        clients["carrier"] = client
        client.send("JWT validated. Registered as carrier.".encode())
        print("Carrier client connected and authenticated.")

        # Forward initial order details to carrier
        client.send(f"shipping details: {carrierInfo}".encode("utf-8"))

        # Handle carrier updates
        while True:
            update_data = client.recv(1024).decode("utf-8")
            if not update_data:
                print("Carrier disconnected.")
                break

            print(f"Update received from carrier: {update_data}")

            # Update order status in the server
            updated_order = f"Updated Order Status: {update_data}"
            print(updated_order)  # Log the update in the server

            # (Optional) Relay updates to any other internal components or logs

    finally:
        client.close()
        print(f"Closed connection from {address}")
        clients["carrier"] = None  # Reset carrier client state

if __name__ == '__main__':
    server_program()
