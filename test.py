import requests

test1 = {
    "repo": "myuser/emoticode",
    "commit_sha": "abc1234567",
    "commit_message": "ugh nothing works again why is everything broken i give up",
    "code": """
def calculate(a,b):
    x = a+b
    return x
"""
}

r = requests.post("http://localhost:5000/review", json=test1)
print("Status code:", r.status_code)
print("Response:", r.text)