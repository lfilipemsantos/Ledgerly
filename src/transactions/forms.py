from django import forms
from .models import Transaction

class DateInput(forms.DateInput):
    input_type = 'date'




