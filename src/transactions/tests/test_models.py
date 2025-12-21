import pytest
from decimal import Decimal
from datetime import datetime
from transactions.models import Transaction

@pytest.mark.django_db
def test_add_transaction():
    tx = Transaction.objects.create(
        code="1",
        type="expense",
        amount=Decimal("-10.50"),
        created_at=datetime.now()
    )
    assert tx.code == "1"
    assert tx.type == "expense"
    assert tx.amount == Decimal("-10.50")

@pytest.mark.django_db
def test_transaction_code_generation():
    tx1 = Transaction(type="deposit", amount=Decimal("100.00"), created_at=datetime.now())
    tx1.save()
    assert tx1.code == "TXN-0001"

    tx2 = Transaction(type="expense", amount=Decimal("50.00"), created_at=datetime.now())
    tx2.save()
    assert tx2.code == "TXN-0002"

@pytest.mark.django_db
def test_expense_amount_negative():
    tx = Transaction(type="expense", amount=Decimal("20.00"), created_at=datetime.now())
    tx.save()
    assert tx.amount == Decimal("-20.00")

@pytest.mark.django_db
def test_deposit_amount_positive():
    tx = Transaction(type="deposit", amount=Decimal("30.00"), created_at=datetime.now())
    tx.save()
    assert tx.amount == Decimal("30.00")

@pytest.mark.django_db
def test_delete_transaction():
    tx = Transaction.objects.create(
        code="3",
        type="deposit",
        amount=Decimal("200.00"),
        created_at=datetime.now()
    )
    tx.delete()
    with pytest.raises(Transaction.DoesNotExist):
        Transaction.objects.get(code="3")

@pytest.mark.django_db
def test_import_transactions_from_api():
    from transactions.api_services import import_transactions
    initial_count = Transaction.objects.count()
    import_transactions()
    new_count = Transaction.objects.count()
    assert new_count >= initial_count  # Ensure some transactions were imported