import cv2
from picamera2 import Picamera2
from pyzbar.pyzbar import decode
import time

class QRReader:
    def __init__(self):
        # Initialize Picamera2
        self.picam2 = Picamera2()
        config = self.picam2.create_preview_configuration(main={"size": (640, 480)})
        self.picam2.configure(config)
        self.picam2.start()
        time.sleep(2)  # Allow time for the camera to warm up

    def read_qr_code(self, frame):
        qr_codes = decode(frame)
        for qr_code in qr_codes:
            (x, y, w, h) = qr_code.rect
            qr_data = qr_code.data.decode("utf-8")
            qr_type = qr_code.type
            print(f"Found QR code: {qr_data} of type: {qr_type}")

    def start_scanning(self):
        while True:
            frame = self.picam2.capture_array()  # Capture the image
            self.read_qr_code(frame)             # Read and decode QR codes
            
            # Exit if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Cleanup
        self.picam2.stop()

if __name__ == "__main__":
    qr_reader = QRReader()
    qr_reader.start_scanning()
