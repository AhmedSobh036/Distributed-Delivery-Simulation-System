import os
import time 
from picamera2 import Picamera2
from datetime import datetime

class Camera:
    def __init__(self):
        self.picam2 = Picamera2()
        self.configure()
        self.uid = 0
        self.save_folder = "/images"
    
    def configure(self):
        camera_config = self.picam2.create_preview_configuration()
        self.picam2.configure(camera_config)
        self.picam2.start()

    def takePicture(self):
        time.sleep(2)
        filename = os.path.join(self.save_folder,f'{datetime.today().strftime("%Y_%m_%d_%H_%M_%S")}_{self.uid}_in_delivery_route.jpg')
        self.picam2.capture_file(filename)
        print(f'Check the proof in {filename}')