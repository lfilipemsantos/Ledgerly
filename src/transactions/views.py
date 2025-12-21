from asyncio.log import logger
from datetime import datetime
from decimal import Decimal
from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse  
from django.template import loader
from django.dispatch import receiver
from django.db.models import Sum
from django.conf import settings
from .models import Transaction
from .api_services import import_transactions


# View to display main page with transactions and balance
def main(request):
    all_transactions = Transaction.objects.all().order_by('-created_at')
    balance = all_transactions.aggregate(balance_sum=Sum("amount"))['balance_sum'] or 0
    expenses_count_today = all_transactions.filter(type='expense', created_at__date=datetime.now().date()).count()

    transactions = get_running_balance(balance, all_transactions)
    #transactions = filter_transactions(transactions, type_filter=request.GET.get('type'))

    context = {
        'transactions': transactions[:10],
        'balance': balance,
        'expenses_count_today': expenses_count_today,
        'expenses_limit': settings.EXPENSES_LIMIT,
    }
    return render(request, 'main.html', context)

# View to add a new transaction
def add_transaction(request):
    if request.method == 'POST':
        transaction_type = request.POST.get('transaction_type')
        amount = request.POST.get('amount')
        transaction = Transaction(type=transaction_type, amount=amount, created_at=datetime.now())
        transaction.save()
        return redirect('/')
    else:
        return redirect('/')

# View to load more transactions via AJAX
def load_more_transactions(request):
    offset = int(request.GET.get("offset", 0))
    balance = Decimal(request.GET.get("balance", 0))

    previous_transactions = Transaction.objects.order_by('-created_at')[:offset]
    previous_running_balance = balance - previous_transactions.aggregate(balance_sum=Sum("amount"))['balance_sum']
    transactions = Transaction.objects.order_by('-created_at')[offset:offset + settings.PAGINATION_LIMIT]

    transactions = get_running_balance(previous_running_balance, transactions)

    '''filtered_transactions = filter_transactions(transactions, type_filter=request.GET.get('type'))
    intersection = set(t['code'] for t in transactions) & set(t['code'] for t in filtered_transactions)'''

    return JsonResponse({"transactions": transactions})

# Function to calculate running balance
def get_running_balance(balance, transactions):
    data = [
        {
            "code": t.code,
            "type": t.type,
            "amount": Decimal(t.amount),
            "created_at": t.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for t in transactions
    ]

    running_balance = balance
    
    previous_amount = None
    for transaction in data:
        if not previous_amount:
            transaction["running_balance"] = running_balance
            previous_amount = transaction["amount"]
        else:
            running_balance -= previous_amount
            previous_amount = transaction["amount"] 
            transaction["running_balance"] = running_balance

    return data

# View to import transactions from external API
def import_transactions_from_api(request):
    import_transactions()
    return redirect('/')

# View to filter transactions
def filter_transactions(transactions, type_filter=None):
    print("Filtering transactions with type:", type_filter)
    if type_filter in ['deposit', 'expense']:
        filtered_transactions = [t for t in transactions if t["type"] == type_filter]
        return filtered_transactions
    return transactions

# View to delete a transaction
def delete_transaction(request, code):
    if request.method == "POST":
        try:
            print("Deleting transaction with code:", code)
            tx = Transaction.objects.get(code=code)
            tx.delete()
            return redirect('/')
        except Transaction.DoesNotExist:
            return redirect('/')


    
