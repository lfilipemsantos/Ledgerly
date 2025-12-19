import requests
from django.utils.dateparse import parse_datetime
from .models import Transaction

API_URL = "https://685efce5c55df675589d49df.mockapi.io/api/v1/transactions"

def get_transactions():
    response = requests.get(API_URL)
    response.raise_for_status()
    data = response.json()
    for item in data:
        code = item["id"]
        amount = float(item["amount"])
        transaction_type = item["type"]
        created_at = parse_datetime(item["createdAt"])
        
        # Convert expense to negative
        if transaction_type == "expense":
            amount = -amount

        # Avoid duplicates
        Transaction.objects.get_or_create(
            code=code,
            defaults={
                "amount": amount,
                "type": transaction_type,
                "created_at": created_at
            }
        )

def import_transactions(transactions_list):
    print(transactions_list)
