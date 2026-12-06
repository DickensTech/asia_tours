from django import forms
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Booking, ContactInquiry, Tour, TourDeparture, TourReview


class ContactForm(forms.ModelForm):
    """Customer inquiry form backed by ContactInquiry."""

    tour = forms.ModelChoiceField(
        queryset=Tour.objects.filter(is_active=True),
        required=False,
        empty_label='General / Not tour-specific',
        label='Related Tour (optional)',
    )

    class Meta:
        model = ContactInquiry
        fields = ['name', 'email', 'subject', 'tour', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Your full name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
            'subject': forms.TextInput(attrs={'placeholder': 'Custom itinerary, group rates, visa help...'}),
            'message': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Tell us about your travel dates, group size, and interests...'}),
        }

    def send_email(self):
        print(
            f"[Asia Tours Inquiry] To: {self.cleaned_data['email']} | "
            f"Subject: {self.cleaned_data.get('subject')} | "
            f"Message: {self.cleaned_data['message']}"
        )


class RegistrationForm(forms.ModelForm):
    """Traveler account registration form."""

    email = forms.EmailField(required=False, label='Email (optional)')
    password = forms.CharField(widget=forms.PasswordInput, min_length=6)
    confirm_password = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'confirm_password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data


class BookingForm(forms.ModelForm):
    """Tour reservation form supporting scheduled departures or custom dates."""

    departure = forms.ModelChoiceField(
        queryset=TourDeparture.objects.none(),
        required=False,
        empty_label='Select a scheduled departure',
        label='Departure Date',
    )
    preferred_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label='Or Preferred Start Date',
    )

    class Meta:
        model = Booking
        fields = [
            'departure',
            'preferred_date',
            'travelers',
            'full_name',
            'email',
            'phone',
            'special_requests',
        ]
        widgets = {
            'travelers': forms.NumberInput(attrs={'min': 1, 'max': 20}),
            'full_name': forms.TextInput(attrs={'placeholder': 'Lead traveler full name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Confirmation email address'}),
            'phone': forms.TextInput(attrs={'placeholder': '+1 555 019 2834'}),
            'special_requests': forms.Textarea(
                attrs={'rows': 3, 'placeholder': 'Dietary needs, room preferences, airport pickup notes...'}
            ),
        }

    def __init__(self, *args, tour=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tour = tour
        today = timezone.localdate()
        if tour is not None:
            self.fields['departure'].queryset = tour.departures.filter(
                is_active=True,
                start_date__gte=today,
                spots_left__gt=0,
            )

    def clean(self):
        cleaned_data = super().clean()
        departure = cleaned_data.get('departure')
        preferred_date = cleaned_data.get('preferred_date')
        travelers = cleaned_data.get('travelers') or 1

        if departure is not None:
            if departure.spots_left < travelers:
                raise forms.ValidationError(
                    f"Only {departure.spots_left} spot(s) remain on the {departure.start_date} departure."
                )
        elif preferred_date is not None:
            if preferred_date < timezone.localdate():
                raise forms.ValidationError('Preferred travel date cannot be in the past.')
        elif self.fields['departure'].queryset.exists():
            raise forms.ValidationError('Please select a departure date or enter a preferred start date.')

        return cleaned_data


class TourReviewForm(forms.ModelForm):
    """Traveler rating and review submission form."""

    RATING_CHOICES = [
        (5, '5 - Extraordinary'),
        (4, '4 - Very Good'),
        (3, '3 - Good'),
        (2, '2 - Fair'),
        (1, '1 - Poor'),
    ]

    rating = forms.TypedChoiceField(
        choices=RATING_CHOICES,
        coerce=int,
        initial=5,
        label='Overall Rating',
    )

    class Meta:
        model = TourReview
        fields = ['rating', 'title', 'travel_date', 'comment']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Summarize your experience'}),
            'travel_date': forms.TextInput(attrs={'placeholder': 'e.g. November 2026'}),
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Share highlights, guides, hotels, and tips for future travelers...'}),
        }
