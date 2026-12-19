import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

client = Hindsight(
    base_url=os.getenv("HINDSIGHT_API_URL"),
    api_key=os.getenv("HINDSIGHT_API_KEY"),
)
bank = os.getenv("HINDSIGHT_BANK_ID")

client.retain(
    bank_id=bank,
    content="User ravi usually logs in from Hyderabad on a Windows laptop between 9 AM and 6 PM.",
)

result = client.recall(bank_id=bank, query="Where does ravi usually log in from?")
for memory in result.results:
    print(memory.text)

client.close()