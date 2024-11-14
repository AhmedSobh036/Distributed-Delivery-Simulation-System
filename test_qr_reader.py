import cv2
from QRReader import QRReader

def main():
    qr_reader = QRReader()

    while True:
        ret, frame = qr_reader.cap.read()
        if not ret:
            print("Failed to capture frame")
            break

        qr_reader.read_qr_code(frame)

        # Display the frame with the QR code rectangle and data
        cv2.imshow("QR Code Reader", frame)

        # Exit the loop when 'q' is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release the webcam and close the window
    qr_reader.cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()