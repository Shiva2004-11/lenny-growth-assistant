import requests

def test_login(username, password):
    url = "http://localhost:8000/api/auth/login"
    data = {
        "username": username,
        "password": password
    }
    try:
        response = requests.post(url, data=data)
        print(f"Testing {username}: status_code={response.status_code}")
        if response.status_code == 200:
            print(f"Success! token: {response.json().get('access_token')[:10]}...")
        else:
            print(f"Failed! error: {response.text}")
    except Exception as e:
        print(f"Error testing {username}: {e}")

if __name__ == "__main__":
    print("Testing username login:")
    test_login("Shiva", "Shiva@123")
    print("\nTesting email login:")
    test_login("shiva2004@gmail.com", "Shiva@123")
