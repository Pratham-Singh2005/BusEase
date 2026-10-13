from django import forms
from .models import Booking, Review, Bus, Route, Schedule
from django.utils import timezone


class SearchForm(forms.Form):
    source = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'From City',
            'list': 'source-list',
        })
    )
    destination = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'To City',
            'list': 'dest-list',
        })
    )
    date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-lg',
            'type': 'date',
        })
    )
    bus_type = forms.ChoiceField(
        choices=[('', 'All Types'), ('AC', 'AC'), ('Non-AC', 'Non-AC'),
                 ('Sleeper', 'Sleeper'), ('Semi-Sleeper', 'Semi-Sleeper'), ('Luxury', 'Luxury')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-lg'})
    )

    def clean_source(self):
        return self.cleaned_data.get('source', '').strip()

    def clean_destination(self):
        return self.cleaned_data.get('destination', '').strip()

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.now().date():
            raise forms.ValidationError("Travel date cannot be in the past.")
        return date


class PassengerDetailsForm(forms.Form):
    passenger_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'})
    )
    passenger_age = forms.IntegerField(
        min_value=1, max_value=120,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Age'})
    )
    passenger_gender = forms.ChoiceField(
        choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    contact = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 XXXXX XXXXX'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@example.com'})
    )


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.RadioSelect(),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your travel experience...'
            }),
        }


class BusForm(forms.ModelForm):
    class Meta:
        model = Bus
        exclude = ['created_at']
        widgets = {
            'bus_number': forms.TextInput(attrs={'class': 'form-control'}),
            'bus_name': forms.TextInput(attrs={'class': 'form-control'}),
            'bus_type': forms.Select(attrs={'class': 'form-control'}),
            'total_seats': forms.NumberInput(attrs={'class': 'form-control'}),
            'operator_name': forms.TextInput(attrs={'class': 'form-control'}),
        }


class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        exclude = ['created_at']
        widgets = {
            'source': forms.TextInput(attrs={'class': 'form-control'}),
            'destination': forms.TextInput(attrs={'class': 'form-control'}),
            'distance_km': forms.NumberInput(attrs={'class': 'form-control'}),
            'base_fare': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        exclude = ['created_at']
        widgets = {
            'bus': forms.Select(attrs={'class': 'form-control'}),
            'route': forms.Select(attrs={'class': 'form-control'}),
            'departure_datetime': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'arrival_datetime': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'fare': forms.NumberInput(attrs={'class': 'form-control'}),
            'available_seats': forms.NumberInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
