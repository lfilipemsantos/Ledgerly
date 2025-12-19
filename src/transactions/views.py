from datetime import datetime
from decimal import Decimal
from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse  
from django.template import loader
from django.dispatch import receiver
from django.db.models import Sum
from django.conf import settings
from .models import Transaction
from .api_services import get_transactions


# Create your views here.
def main(request): 
    transactions = Transaction.objects.all().order_by('-created_at')
    balance = transactions.aggregate(balance_sum=Sum("amount"))['balance_sum'] or 0
    expenses_count_today = transactions.filter(type='expense', created_at__date=datetime.now().date()).count()

    transactions = get_running_balance(balance, transactions)
    context = {
        'transactions': transactions[:10],
        'balance': balance,
        'expenses_count_today': expenses_count_today,
        'expenses_limit': settings.EXPENSES_LIMIT,
    }
    return render(request, 'main.html', context)


def add_transaction(request):
    if request.method == 'POST':
        transaction_type = request.POST.get('transaction_type')
        amount = request.POST.get('amount')
        transaction = Transaction(type=transaction_type, amount=amount, created_at=datetime.now())
        transaction.save()
        return redirect('/')
    else:
        return HttpResponse("Invalid request method.", status=400)


def load_more_transactions(request):
    print('-'*20)
    print(request.GET)
    offset = int(request.GET.get("offset", 0))
    balance = Decimal(request.GET.get("balance", 0))

    limit = 10
    previous_transactions = Transaction.objects.order_by('-created_at')[:offset]
    previous_running_balance = balance - previous_transactions.aggregate(balance_sum=Sum("amount"))['balance_sum']
    transactions = Transaction.objects.order_by('-created_at')[offset:offset+limit]

    transactions = get_running_balance(previous_running_balance, transactions)
    return JsonResponse({"transactions": transactions})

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


def import_transactions_from_api(request):
    get_transactions()
    return redirect('/')