import jwt #pip install pyjwt
import time

# Secret key for signing JWT tokens
SECRET_KEY = "mysecret"

# Function to generate a JWT token
def generate_jwt():
    payload = {
        'drone_id': 'drone_01',  # Drone identifier
        'exp': time.time() + 36000000  # Token expires in 30 seconds
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return token

# Function to validate a JWT token
def validate_jwt(token):
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        print(decoded['drone_id'])
        # Check token expiration
        if decoded['exp'] < time.time():
            print("Token expired.")
            return False
        return True
    except jwt.ExpiredSignatureError:
        print("Signature has expired.")
        return False
    except jwt.InvalidTokenError:
        print("Invalid token.")
        return False

if __name__ == '__main__':
    token = generate_jwt()
    print(f"Generated token: {token}")
    print(f"Token validation: {validate_jwt(token)}")
    time.sleep(31)
    print(f"Token validation: {validate_jwt(token)}")