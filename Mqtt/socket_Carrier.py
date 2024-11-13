import socket
from jwt_module import generate_jwt
from datetime import datetime

def carrier_client_program():
    host = socket.gethostname()
    port = 15789

    client_socket = socket.socket()
    client_socket.connect((host, port))
    print(client_socket.recv(1024).decode("utf-8"))

    # Authenticate with JWT
    jwt_token = generate_jwt()
    client_socket.send(jwt_token.encode("utf-8"))
    response = client_socket.recv(1024).decode("utf-8")
    if "Invalid JWT" in response:
        print("JWT authentication failed.")
        client_socket.close()
        return

    # Receive order details from the server
    initial_order_details = client_socket.recv(1024).decode("utf-8")
    print(f"Initial order details received: {initial_order_details}")

    # Send status updates
    status_updates = [
        {"state": "Processing", "location": "Processing", "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
        {"state": "In Transit", "location": "Dispatch Center", "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
        {"state": "Out for Delivery", "location": "Distribution Hub", "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
        {"state": "Delivered", "location": "Customer Address", "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    ]

    for update in status_updates:
        client_socket.settimeout(5)
        client_socket.send(str(update).encode("utf-8"))
        print(f"Sent update to server: {update}")

    client_socket.close()

if __name__ == '__main__':
    carrier_client_program()
