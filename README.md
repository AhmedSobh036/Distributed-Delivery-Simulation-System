# Ahmend Anthony Minh Store

## Overview
- the goal of the project was to use lecture class topics for a user/seller purchasing interaction.
- we use Mqtt, Publisher/Subscriber for the comunication of the order.
- encryption is used for keeping information hidden from attackers and api tokens for autherization
- camera functionalities are used for scanning a qrcode for the order information and picture for proof of delivery

## Features/Functionality 

- Mqtt has 1 publish and 2 subscribers
- the 1 publisher is the publisher seller and the 2 subscribers are the subcriber client and subscriber carrier.
- publisher seller contains the main code to the project. it sends to the clients and sends to the apis. it sends tokens to the api and encrypts information from one broker to another. the purchase is added, and update from within.

- subscriber client connects to publisher sellers. when connected the client is subscribed to their own topic. the information is than passes between the seller and client using encryption.

- subscriber carrier when connected subrcibes to the topics. information is exchanged between carier and seller since this is a hybrice relation rather than a regular publisher subscriber relation like client/seller. information is passed using encryption, 2 keys( public and private). carrier isd incharge of population the qrcode info.

- jwt module is what is used as the api token

- the app.py for the seller is in chagre of displaying the dashboard overview. all the orders at once. you can aslo see the clients view which i determinded by the id. the dashboard information is updates when the status has chaged ex from in progress to delivered.the first step of each route is to validate if the token is valide. if ti is it will continue if not it will return a 401

- the app.py for carrier is in charge of display the shipment status to the dashboard. the original information when a shipment is first stareted and the update route. the individual shipment of  a specific upcid or all of them. the first step of each route is to validate if the token is valide. if ti is it will continue if not it will return a 401

## With Camera
- Our code runs the simulation with hardcoded url just for testing. To run the application with the camera and the qrcode reader:
- Uncomment lines:
    - 9
    - 10
    - 13
    - 173
    - 174
    - 259
    - 270
- Comment lines: 
    - 175

## Issues
- Docker isnt running




