import uuid

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Tour(models.Model):
    """Represents a curated travel tour package across Asia."""

    TRAVEL_STYLE_CHOICES = [
        ('cultural', 'Cultural & Heritage'),
        ('adventure', 'Adventure & Trekking'),
        ('culinary', 'Culinary & Street Food'),
        ('wellness', 'Wellness & Retreat'),
        ('island', 'Island & Coastal'),
        ('family', 'Family Discovery'),
    ]

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy / Relaxed'),
        ('moderate', 'Moderate'),
        ('challenging', 'Active / Challenging'),
    ]

    # Core legacy fields preserved for backward compatibility
    origin_country = models.CharField(max_length=100)
    destination_country = models.CharField(max_length=100)
    number_of_nights = models.IntegerField()
    price = models.IntegerField()

    # Extended real-world tour catalog fields
    title = models.CharField(max_length=180, blank=True, default='')
    slug = models.SlugField(max_length=200, unique=True, blank=True, null=True)
    tagline = models.CharField(max_length=220, blank=True, default='')
    summary = models.TextField(blank=True, default='')
    highlights = models.TextField(
        blank=True,
        default='',
        help_text='Enter one highlight per line.',
    )
    inclusions = models.TextField(
        blank=True,
        default='',
        help_text='Enter one included item per line.',
    )
    exclusions = models.TextField(
        blank=True,
        default='',
        help_text='Enter one excluded item per line.',
    )
    travel_style = models.CharField(
        max_length=40,
        choices=TRAVEL_STYLE_CHOICES,
        default='cultural',
    )
    difficulty_level = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='moderate',
    )
    max_group_size = models.PositiveIntegerField(default=14)
    min_age = models.PositiveIntegerField(default=12)
    departure_city = models.CharField(max_length=100, blank=True, default='')
    arrival_city = models.CharField(max_length=100, blank=True, default='')
    languages = models.CharField(max_length=120, default='English')
    image_url = models.URLField(max_length=500, blank=True, default='')
    badge_label = models.CharField(max_length=40, blank=True, default='')
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-is_featured', '-created_at', 'id']

    @property
    def display_title(self):
        if self.title:
            return self.title
        return f"{self.destination_country} Discovery ({self.number_of_nights} Nights)"

    @property
    def duration_days(self):
        return max(1, (self.number_of_nights or 0) + 1)

    @property
    def highlight_list(self):
        return [line.strip() for line in self.highlights.splitlines() if line.strip()]

    @property
    def inclusion_list(self):
        return [line.strip() for line in self.inclusions.splitlines() if line.strip()]

    @property
    def exclusion_list(self):
        return [line.strip() for line in self.exclusions.splitlines() if line.strip()]

    @property
    def average_rating(self):
        if hasattr(self, 'annotated_avg_rating') and self.annotated_avg_rating is not None:
            return round(float(self.annotated_avg_rating), 1)
        agg = self.reviews.aggregate(avg=models.Avg('rating'))['avg']
        return round(float(agg), 1) if agg is not None else None

    @property
    def review_count(self):
        if hasattr(self, 'annotated_review_count'):
            return self.annotated_review_count
        return self.reviews.count()

    @property
    def next_departure(self):
        today = timezone.localdate()
        return self.departures.filter(
            is_active=True,
            start_date__gte=today,
            spots_left__gt=0,
        ).first()

    def _generate_unique_slug(self):
        base = slugify(self.display_title) or f"tour-{self.destination_country.lower()}"
        base = base[:185]
        candidate = base
        counter = 2
        while Tour.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
            candidate = f"{base}-{counter}"
            counter += 1
        return candidate

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        if self.slug:
            return reverse('tour_detail', kwargs={'slug': self.slug})
        return reverse('tour_list')

    def __str__(self):
        return (
            f"{self.display_title} — {self.origin_country} to {self.destination_country} "
            f"({self.number_of_nights} nights, ${self.price})"
        )


class TourItineraryDay(models.Model):
    """Day-by-day itinerary entry for a Tour."""

    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='itinerary_days',
    )
    day_number = models.PositiveIntegerField()
    title = models.CharField(max_length=180)
    location = models.CharField(max_length=120, blank=True, default='')
    description = models.TextField()
    meals_included = models.CharField(max_length=100, blank=True, default='')
    accommodation = models.CharField(max_length=150, blank=True, default='')

    class Meta:
        ordering = ['day_number']
        constraints = [
            models.UniqueConstraint(
                fields=['tour', 'day_number'],
                name='unique_tour_day_number',
            ),
        ]

    def __str__(self):
        return f"{self.tour.display_title} — Day {self.day_number}: {self.title}"


class TourDeparture(models.Model):
    """Scheduled departure window with live spot availability."""

    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='departures',
    )
    start_date = models.DateField()
    end_date = models.DateField()
    spots_total = models.PositiveIntegerField(default=14)
    spots_left = models.PositiveIntegerField(default=14)
    price_override = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Optional seasonal per-person price override in USD.',
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['start_date']

    @property
    def effective_price(self):
        return self.price_override if self.price_override is not None else self.tour.price

    def __str__(self):
        return f"{self.tour.display_title} ({self.start_date} to {self.end_date}) — {self.spots_left} left"


class Booking(models.Model):
    """Customer tour reservation with reference code and snapshot pricing."""

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('pending', 'Pending Review'),
        ('cancelled', 'Cancelled'),
    ]

    reference_code = models.CharField(max_length=24, unique=True, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    departure = models.ForeignKey(
        TourDeparture,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bookings',
    )
    preferred_date = models.DateField(null=True, blank=True)
    travelers = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(20)],
    )
    unit_price = models.PositiveIntegerField()
    total_price = models.PositiveIntegerField()
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True, default='')
    special_requests = models.TextField(blank=True, default='')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='confirmed',
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.reference_code:
            date_tag = timezone.localdate().strftime('%y%m%d')
            token = uuid.uuid4().hex[:4].upper()
            self.reference_code = f"AT-{date_tag}-{token}"
        if self.unit_price is not None and self.travelers:
            self.total_price = self.unit_price * self.travelers
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference_code} — {self.tour.display_title} ({self.user.username})"


class TourReview(models.Model):
    """Verified traveler rating and written review for a tour."""

    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='reviews',
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tour_reviews',
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    title = models.CharField(max_length=140)
    comment = models.TextField()
    travel_date = models.CharField(max_length=40, blank=True, default='')
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['tour', 'user'],
                name='unique_review_per_user_tour',
            ),
        ]

    def __str__(self):
        return f"{self.tour.display_title} — {self.rating}/5 by {self.user.username}"


class WishlistItem(models.Model):
    """Saved favorite tour for a logged-in traveler."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='wishlist_items',
    )
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='wishlisted_by',
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'tour'],
                name='unique_wishlist_user_tour',
            ),
        ]

    def __str__(self):
        return f"{self.user.username} saved {self.tour.display_title}"


class ContactInquiry(models.Model):
    """Persisted customer inquiry from the Contact page or a specific tour."""

    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=160, blank=True, default='General Inquiry')
    tour = models.ForeignKey(
        Tour,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inquiries',
    )
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Contact inquiries'

    def __str__(self):
        return f"{self.subject} from {self.name} ({self.email})"
