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

    while True:
        client, address = server_socket.accept()
        client_thread = Thread(target=handle_client, args=(client, address), daemon=True)
        client_thread.start()

def handle_client(client, address):
    try:
        client.send("Connected to server".encode())
        jwt_token = client.recv(1024).decode("utf-8")
        if not validate_jwt(jwt_token):
            client.send("Invalid JWT".encode())
            client.close()
            return
        client.send("JWT validated. Specify your role (buyer/carrier).".encode())

        # Get role from client (buyer or carrier)
        role = client.recv(1024).decode("utf-8")
        if role not in clients:
            client.send(f"Unknown role '{role}'. Disconnecting.".encode())
            client.close()
            return
        clients[role] = client  # Register client by role
        client.send(f"Registered as {role}.".encode())

        # Buyer sends an order
        if role == "buyer":
            handle_buyer(client)

        # Carrier sends status updates
        elif role == "carrier":
            handle_carrier(client)

    finally:
        client.close()
        print(f"Closed connection from {address}")
        if clients[role] == client:
            clients[role] = None

def handle_buyer(client):
    # Step 1: Receive Order from Buyer
    order_data = client.recv(1024).decode("utf-8")
    print(f"Order received from buyer: {order_data}")

    # Step 2: Send initial response to buyer
    order_response = {
        "UPCid": "123456789",
        "state": "Processing",
        "location": "Warehouse A",
        "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    client.send(str(order_response).encode("utf-8"))

    # Wait for carrier updates to forward to buyer
    while clients["carrier"] is not None:
        pass  # Wait until carrier sends updates

def handle_carrier(client):
    # Step 3: Receive updates from Carrier and forward to Buyer
    while True:
        update_data = client.recv(1024).decode("utf-8")
        print(f"Update received from carrier: {update_data}")

        # Forward update to buyer if connected
        if clients["buyer"] is not None:
            clients["buyer"].send(update_data.encode("utf-8"))
        else:
            print("No buyer connected to receive updates.")

if __name__ == '__main__':
    server_program()
