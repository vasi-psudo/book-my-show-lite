from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Booking

class SeatSelectionForm(forms.Form):
    selected_seats = forms.MultipleChoiceField(widget=forms.CheckboxSelectMultiple, required=True)

    def __init__(self, *args, **kwargs):
        seats = kwargs.pop('seats', [])
        super().__init__(*args, **kwargs)
        self.fields['selected_seats'].choices = [(seat.id, str(seat)) for seat in seats]

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')