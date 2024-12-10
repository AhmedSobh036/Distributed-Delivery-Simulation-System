import os
import time 
from picamera2 import Picamera2
from datetime import datetime


def takePicture():
    picam2 = Picamera2()
    camera_config = picam2.create_preview_configuration()
    picam2.configure(camera_config)
    picam2.start()
    uid = 0
    save_folder = "/images"
    time.sleep(2)
    filename = os.path.join(save_folder,f'{datetime.today().strftime("%Y_%m_%d_%H_%M_%S")}_{uid}_in_delivery_route.jpg')
    picam2.capture_file(filename)
    print(f'Check the proof in {filename}')