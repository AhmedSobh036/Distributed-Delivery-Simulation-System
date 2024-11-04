'''
Example from https://www.digitalocean.com/community/tutorials/python-socket-programming-server-client
'''

import socket
from threading import Thread

from jwt_module import validate_jwt

def server_program():
    host = socket.gethostname()
    port = 15789  # initiate port number above 1024

    '''
    If server is behind a firewall, you need to add the port, example with ufw:
    sudo ufw allow 15789
    '''
    server_socket = socket.socket()  # get instance
    # look closely. The bind() function takes tuple as argument
    server_socket.bind((host, port))  # bind host address and port together

    # configure how many client the server can listen simultaneously
    server_socket.listen(2)
    

    while True:
        print("Ready to handle clients...")        
        client, address = server_socket.accept()
        clientThread=Thread(target=handle_client, args=(client,address,port), daemon=False)
        clientThread.start()
    
def handle_client(client,address,port):
    try:
        client.send(f"I am the server accepting connections on port {port}...".encode())
        print("Connection from: " + str(address))
        while True:
            data=client.recv(1024)
            if not data:
                break
            decoded_data=data.decode("utf-8")
            print("from connected user: " + str(decoded_data))
            tokenMatch=validate_jwt(data)
            if tokenMatch is False:
                client.close() 
            else:
                response ="valid"
                client.send(response.encode("utf-8"))
    finally:
        client.close()
        print(f"Closed Connection  {address} ")



if __name__ == '__main__':
    server_program()