import socket
import time
from jwt_module import generate_jwt

def client_program():
    host = socket.gethostname()
    port = 15789 

    client_socket = socket.socket() 
    client_socket.connect((host, port))  

    # Set a timeout on the socket so that it doesn't block keyboard in the loop
    client_socket.settimeout(5)  # Timeout after 5 seconds

    print(f'Connected to host {host} on port {port}')
    
    message = client_socket.recv(1024).decode("utf-8")
    print(f"Message received from the server: {message}")

    # Generate and send token to the server
    jwt_token = generate_jwt()
    client_socket.send(jwt_token.encode("utf-8"))
    print(f"Sent JWT token to server: {jwt_token}")

    try:
        while True:
            print("Waiting for server validation...")

            try:
                data = client_socket.recv(1024)

                if not data:
                    print("No data received. Server may have disconnected.")
                    break

                decoded_data = data.decode("utf-8")
                print(f"Server response: {decoded_data}")
                
            # searched this up online. the timeout period allows the user to ctrl + c to close the server program 
            except socket.timeout:
                print("Drone on Stand By")

    except KeyboardInterrupt:
        print("Client interrupted by user. Closing connection.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client_socket.close()
        print("Connection closed.")

if __name__ == '__main__':
    client_program()
