import cv2
from pyzbar.pyzbar import decode

class QRReader: 
  def read_qr_code(frame):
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
          return f"{qr_data}"

  def qr_getter():
      cap = cv2.VideoCapture(0)  # Use the first webcam available
      while True:
          ret, frame = cap.read()
          if not ret:
              break
          QRReader.read_qr_code(frame)
          cv2.imshow("QR Code Scanner", frame)
          
          # Exit if 'q' is pressed
          if cv2.waitKey(1) & 0xFF == ord('q'):
              break

      # Cleanup
      cap.release()
      cv2.destroyAllWindows()