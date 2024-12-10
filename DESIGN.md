# Ahmend Anthony Minh Store

# Design
![draw.io uml diagram](images/uml.drawio.png)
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

