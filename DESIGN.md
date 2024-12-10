# Ahmend Anthony Minh Store

# Design
![draw.io uml diagram](images/uml.drawio.png)

# Design Choice
The design of this application focuses on modularity and functionality, with each component addressing a specific responsibility. The Carrier module handles shipment data and RESTful APIs, ensuring secure and efficient operations through JWT validation. The Camera module enables capturing proof-of-delivery images with time-stamped filenames for traceability. The QRReader module integrates QR code scanning, facilitating easy identification and tracking of shipments. These modules interact loosely, maintaining separation of concerns, which enhances scalability and simplifies maintenance. We have multiple jwt_module files since we kept facing an error ```module not found``` and the only way we figured out how to fix it is to place the jwt module in the same directory of the file using it. 
# Setup (How do you install and run)
- First clone the repository 
- Create a environemnt and enter it
- Download all the dependencies from requirements.txt
- ```cd``` into the Mqtt directory and run the command ```sudo docker compose up -d```
- Create 6 bash terminals and run the command ```export PYTHONPATH=.``` in each one.
- Run the following files in this order one in each terminal:
    - ```python AllOrdersDashboard.py```
    - ```python seller/app.py```
    - ```python carrier/app.py```
    - ```cd Mqtt``` then ```python Subscriber_Client.py```
    - ```cd Mqtt``` then ```python Subscriber_Carrier.py```
    - ```cd Mqtt``` then ```python Publisher_Seller.py```
- Once you run the Publisher_Seller.py if you open the dashboard you should see the simulation running.

