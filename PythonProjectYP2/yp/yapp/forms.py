from django import forms
from django.forms import DateInput
from .models import Guests, Rooms, Staff, CategoryNumbers, AdditionalServices, Habitation

class GuestsForm(forms.ModelForm):
    class Meta:
        model = Guests
        fields = '__all__'
        widgets = {
            'birthdate': DateInput(attrs={'type': 'date'}),
        }

class RoomsForm(forms.ModelForm):
    class Meta:
        model = Rooms
        fields = '__all__'

class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = '__all__'

class CategoryNumbersForm(forms.ModelForm):
    class Meta:
        model = CategoryNumbers
        fields = '__all__'

class AdditionalServicesForm(forms.ModelForm):
    class Meta:
        model = AdditionalServices
        fields = '__all__'

class HabitationForm(forms.ModelForm):
    class Meta:
        model = Habitation
        fields = '__all__'
        widgets = {
            'arrival_date': DateInput(attrs={'type': 'date'}),
            'departure_date': DateInput(attrs={'type': 'date'}),
        }