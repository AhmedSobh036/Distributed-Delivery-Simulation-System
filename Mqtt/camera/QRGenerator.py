import qrcode
import json

def generate_qr_code(data, filename):
    # Convert the data to a JSON string
    data_str = json.dumps(data, indent=4)
    
    # Generate the QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data_str)
    qr.make(fit=True)

    # Create an image from the QR Code instance
    img = qr.make_image(fill='black', back_color='white')
    
    # Save the image to a file
    img.save(filename)

# Example data
data1 = {
    "UPC_1": {
        "UPC_ID": "UPC_1",
        "client_info": {
            "product_id": "12345",
            "name": "Victor Ponce",
            "phone": "5141234560",
            "destination": {
                "country": "Canada",
                "province": "QC",
                "city": "Montreal",
                "postal_code": "H3A 1B1",
                "latitude": 45.5017,
                "longitude": -73.5673,
                "door": "1007"
            }
        },
        "locations": ["seller_warehouse_bin", "truck_origin", "distribution_center", "buyer’s_home"],
        "datetime": "2024-10-31-10:35:22"
    }
}

data2 = {
    "UPC_1": {
        "UPC_ID": "UPC_1",
        "state": "in origin",
        "locations": {
            "country_destination": {"province": "QC", "city": "Montreal", "postal_code": "H3A 1B1"},
        },
        "datetime": "2024-10-31-10:40:22"
    }
}

# Generate QR codes for the example data
generate_qr_code(data1, "qr_code1.png")
generate_qr_code(data2, "qr_code2.png")