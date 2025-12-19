from decimal import Decimal, InvalidOperation
from django.db import models

class Transaction(models.Model):
    code = models.CharField(max_length=50, primary_key=True, editable=False)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    type = models.CharField(
        max_length=10,
        choices=[("deposit", "Deposit"), ("expense", "Expense")]
    )
    created_at = models.DateTimeField()

    CODE_PREFIX = "TXN-"
    CODE_PADDING = 4

    def _generate_code(self):
        last = Transaction.objects.order_by('-code').first()
        if not last or not last.code.startswith(self.CODE_PREFIX):
            next_num = 1
        else:
            try:
                num_part = last.code.split('-', 1)[1]
                next_num = int(num_part) + 1
            except Exception:
                next_num = 1
        return f"{self.CODE_PREFIX}{str(next_num).zfill(self.CODE_PADDING)}"
    

    def save(self, *args, **kwargs):
        if self.type == "expense" and Decimal(self.amount) > 0:
            try:
                self.amount = -Decimal(self.amount)
            except (InvalidOperation, TypeError):
                self.amount = Decimal("0.00")
        if not self.code:
            self.code = self._generate_code()
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} | {self.type} | {self.amount}"    

