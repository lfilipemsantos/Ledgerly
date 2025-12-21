from datetime import datetime, time
from django.utils.dateparse import parse_datetime
from .models import Transaction
from pydantic import BaseModel
import requests
import logging 

logger = logging.getLogger(__name__)

API_URL = "https://685efce5c55df675589d49df.mockapi.io/api/v1/transactions"
MAX_RETRIES = 5
RETRY_DELAY = 2 # seconds


class APIResponse(BaseModel):
    id: str
    amount: float
    type: str
    createdAt: datetime


# Function to get transactions from external API with retries
def get_transactions():
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(API_URL)
            print(response)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
            else:
                raise e
            

# Function to import api transactions into the database
def import_transactions():
    data = get_transactions()
    if data:
        for item in data:
            api_response = APIResponse(**item)
            
            # Convert expense to negative
            if api_response.type == "expense":
                api_response.amount = -api_response.amount
            # Avoid duplicates
            transaction_obj, created = Transaction.objects.update_or_create(
                code=api_response.id,
                defaults={
                    "amount": api_response.amount,
                    "type": api_response.type,
                    "created_at": api_response.createdAt
                }
            )

            if created:
                logger.info(f"Created new transaction {transaction_obj.code} | amount={transaction_obj.amount} | type={transaction_obj.type}")
            else:
                logger.info(f"Updated transaction {transaction_obj.code} | amount={transaction_obj.amount} | type={transaction_obj.type}")


