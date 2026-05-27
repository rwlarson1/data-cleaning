import requests, json

url = "http://127.0.0.1:5000/api/clean"

body = {
    "data": [
        {
            "name": "Cookie",
            "price": "3.50",
            "quantity": "10"
            },
        {
            "name": "Muffin",
            "price": "five",
            "quantity": "8"
            },
        {
            "name": "Cookie",
            "price": "3.50",
            "quantity": "10"
            },
        {
            "name": "Brownie",
            "price": None,
            "quantity": "4"
            }
        ],
    "actions": [
        {
            "action": "fix_data_types",
            "fixes": {
                "force_float": ["price"],
                "force_int": ["quantity"]
                }
            },
        {
            "action": "remove_missing"
        },
        {
            "action": "drop_duplicates"
        }
        ]
    }

response = requests.post(url, json=body)

print(json.dumps(response.json(), indent=4))