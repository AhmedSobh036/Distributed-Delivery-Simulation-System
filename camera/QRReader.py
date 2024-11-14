import cv2
from pyzbar.pyzbar import decode

class QRReader:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)  # Use the first webcam available

    def read_qr_code(self, frame):
        qr_codes = decode(frame)
        for qr_code in qr_codes:
            (x, y, w, h) = qr_code.rect
            # Draw a rectangle around the QR code
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            qr_data = qr_code.data.decode("utf-8")
            qr_type = qr_code.type
            # Display the QR code data and type
            text = f"{qr_data}"
            cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            print(f"{qr_data}")

    