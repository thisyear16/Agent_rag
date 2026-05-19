import requests

# 电商咨询
response = requests.post(
    "http://localhost:8000/api/v1/query",
    json={
        "query": "我买的智能手环可以退货吗？",
        "session_id": "user_001"
    }
)
print(response.json())

# 广告咨询
response = requests.post(
    "http://localhost:8000/api/v1/query",
    json={
        "query": "如何设置广告投放预算？",
        "session_id": "user_002"
    }
)
print(response.json())