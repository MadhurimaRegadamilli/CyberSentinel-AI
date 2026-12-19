from memory.hindsight_memory import remember, recall_history, client
from agents.detection import detect

login = {"user": "ravi", "city": "Bengaluru", "device": "Windows laptop", "hour": 11}

print("Before:", detect(login, recall_history("ravi")))

remember("Verified safe: user ravi logged in from Bengaluru on a Windows laptop during genuine travel.")

print("After:", detect(login, recall_history("ravi")))
client.close()