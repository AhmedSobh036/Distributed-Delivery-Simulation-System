import DestinationInfo


class ClientInfo:
    def __init__(self,productID,name,phone,destination:DestinationInfo):
        self.productID=productID
        self.name=name
        self.phone=phone
        self.destination=destination