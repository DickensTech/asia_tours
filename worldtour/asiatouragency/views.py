from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Avg, Count, Min, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.decorators.http import require_POST

from .forms import BookingForm, ContactForm, RegistrationForm, TourReviewForm
from .models import Booking, Tour, TourDeparture, TourReview, WishlistItem


def _annotated_tours_queryset():
    """Return active tours annotated with aggregate review metrics."""
    return (
        Tour.objects.filter(is_active=True)
        .annotate(
            annotated_avg_rating=Avg('reviews__rating'),
            annotated_review_count=Count('reviews', distinct=True),
        )
    )


def _user_wishlist_ids(user):
    if user.is_authenticated:
        return set(WishlistItem.objects.filter(user=user).values_list('tour_id', flat=True))
    return set()


def _safe_next_url(request, default='home'):
    candidate = request.POST.get('next') or request.GET.get('next')
    if candidate and url_has_allowed_host_and_scheme(candidate, allowed_hosts={request.get_host()}):
        return candidate
    return default


def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data.get('email', '')
            password = form.cleaned_data['password']
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            messages.success(request, f'Welcome to Asia Tours, {user.username}! Your account is ready.')
            return redirect('home')
    else:
        form = RegistrationForm()
    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}.')
            return redirect(_safe_next_url(request, default='home'))
        error_message = 'Invalid username or password.'
        return render(request, 'registration/login.html', {'error_message': error_message})
    return render(request, 'registration/login.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('home')
    return redirect('home')


def home_view(request):
    """Public storefront showcasing featured Asia tours, destinations, and traveler trust."""
    base_qs = _annotated_tours_queryset()
    featured_tours = list(base_qs.filter(is_featured=True)[:6])
    if not featured_tours:
        featured_tours = list(base_qs[:6])

    destinations = (
        Tour.objects.filter(is_active=True)
        .values('destination_country')
        .annotate(tour_count=Count('id'), min_price=Min('price'))
        .order_by('-tour_count', 'destination_country')[:6]
    )

    recent_reviews = (
        TourReview.objects.select_related('tour', 'user')
        .filter(rating__gte=4, tour__is_active=True)[:3]
    )

    context = {
        'featured_tours': featured_tours,
        'destinations': destinations,
        'travel_styles': Tour.TRAVEL_STYLE_CHOICES,
        'total_tours_count': base_qs.count(),
        'total_countries_count': (
            Tour.objects.filter(is_active=True).values('destination_country').distinct().count()
        ),
        'recent_reviews': recent_reviews,
        'wishlist_ids': _user_wishlist_ids(request.user),
    }
    return render(request, 'tours/home.html', context)


def tour_list_view(request):
    """Full searchable & filterable tour catalog."""
    tours = _annotated_tours_queryset()

    query = request.GET.get('q', '').strip()
    country = request.GET.get('country', '').strip()
    style = request.GET.get('style', '').strip()
    difficulty = request.GET.get('difficulty', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    max_nights = request.GET.get('max_nights', '').strip()
    sort = request.GET.get('sort', 'featured').strip()

    if query:
        tours = tours.filter(
            Q(title__icontains=query)
            | Q(destination_country__icontains=query)
            | Q(origin_country__icontains=query)
            | Q(tagline__icontains=query)
            | Q(summary__icontains=query)
        )
    if country:
        tours = tours.filter(destination_country__iexact=country)
    if style:
        tours = tours.filter(travel_style=style)
    if difficulty:
        tours = tours.filter(difficulty_level=difficulty)
    if max_price.isdigit():
        tours = tours.filter(price__lte=int(max_price))
    if max_nights.isdigit():
        tours = tours.filter(number_of_nights__lte=int(max_nights))

    sort_mapping = {
        'featured': ('-is_featured', '-created_at', 'id'),
        'price_asc': ('price', 'id'),
        'price_desc': ('-price', 'id'),
        'duration_asc': ('number_of_nights', 'price'),
        'rating': ('-annotated_avg_rating', '-annotated_review_count', 'id'),
    }
    tours = tours.order_by(*sort_mapping.get(sort, sort_mapping['featured']))

    paginator = Paginator(tours, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    countries = (
        Tour.objects.filter(is_active=True)
        .values_list('destination_country', flat=True)
        .distinct()
        .order_by('destination_country')
    )

    filter_params = request.GET.copy()
    filter_params.pop('page', None)

    context = {
        'page_obj': page_obj,
        'tours': page_obj.object_list,
        'countries': countries,
        'travel_styles': Tour.TRAVEL_STYLE_CHOICES,
        'difficulties': Tour.DIFFICULTY_CHOICES,
        'current_filters': {
            'q': query,
            'country': country,
            'style': style,
            'difficulty': difficulty,
            'max_price': max_price,
            'max_nights': max_nights,
            'sort': sort,
        },
        'filter_query_string': filter_params.urlencode(),
        'wishlist_ids': _user_wishlist_ids(request.user),
    }
    return render(request, 'tours/tour_list.html', context)


def tour_detail_view(request, slug):
    """Detailed tour page with itinerary, departures, reviews, and booking widget."""
    tour = get_object_or_404(
        _annotated_tours_queryset().prefetch_related('itinerary_days', 'reviews__user'),
        slug=slug,
    )
    today = timezone.localdate()
    departures = tour.departures.filter(is_active=True, start_date__gte=today).order_by('start_date')
    reviews = tour.reviews.select_related('user').all()

    initial_booking = {}
    if request.user.is_authenticated:
        full_name = f'{request.user.first_name} {request.user.last_name}'.strip() or request.user.username
        initial_booking = {'full_name': full_name, 'email': request.user.email}

    booking_form = BookingForm(tour=tour, initial=initial_booking)

    existing_review = None
    if request.user.is_authenticated:
        existing_review = reviews.filter(user=request.user).first()
    review_form = TourReviewForm(instance=existing_review)

    related_tours = (
        _annotated_tours_queryset()
        .filter(Q(destination_country=tour.destination_country) | Q(travel_style=tour.travel_style))
        .exclude(pk=tour.pk)[:3]
    )

    context = {
        'tour': tour,
        'itinerary_days': tour.itinerary_days.all(),
        'departures': departures,
        'reviews': reviews,
        'booking_form': booking_form,
        'review_form': review_form,
        'existing_review': existing_review,
        'is_wishlisted': tour.id in _user_wishlist_ids(request.user),
        'related_tours': related_tours,
    }
    return render(request, 'tours/tour_detail.html', context)


@login_required
def book_tour_view(request, slug):
    """Create a tour booking with atomic departure spot reservation."""
    tour = get_object_or_404(_annotated_tours_queryset(), slug=slug)
    initial = {
        'full_name': f'{request.user.first_name} {request.user.last_name}'.strip() or request.user.username,
        'email': request.user.email,
    }

    if request.method == 'POST':
        form = BookingForm(request.POST, tour=tour)
        if form.is_valid():
            with transaction.atomic():
                departure = form.cleaned_data.get('departure')
                travelers = form.cleaned_data['travelers']
                unit_price = tour.price

                if departure is not None:
                    locked_departure = TourDeparture.objects.select_for_update().get(pk=departure.pk)
                    if locked_departure.spots_left < travelers:
                        form.add_error(
                            'travelers',
                            f'Only {locked_departure.spots_left} spot(s) left on this departure.',
                        )
                        return render(request, 'tours/book_tour.html', {'tour': tour, 'form': form})
                    locked_departure.spots_left -= travelers
                    locked_departure.save(update_fields=['spots_left'])
                    unit_price = locked_departure.effective_price

                booking = form.save(commit=False)
                booking.user = request.user
                booking.tour = tour
                booking.unit_price = unit_price
                booking.total_price = unit_price * travelers
                booking.status = 'confirmed'
                booking.save()

            messages.success(
                request,
                f'Booking {booking.reference_code} confirmed for {tour.display_title}!',
            )
            return redirect('booking_confirmation', reference_code=booking.reference_code)
    else:
        form = BookingForm(tour=tour, initial=initial)

    return render(request, 'tours/book_tour.html', {'tour': tour, 'form': form})


@login_required
def booking_confirmation_view(request, reference_code):
    """Display confirmed booking voucher and trip details."""
    if request.user.is_staff:
        booking = get_object_or_404(Booking.objects.select_related('tour', 'departure'), reference_code=reference_code)
    else:
        booking = get_object_or_404(
            Booking.objects.select_related('tour', 'departure'),
            reference_code=reference_code,
            user=request.user,
        )
    return render(request, 'tours/booking_confirmation.html', {'booking': booking})


@login_required
def my_trips_view(request):
    """Traveler dashboard with upcoming bookings, past/cancelled bookings, and wishlist."""
    bookings = (
        Booking.objects.filter(user=request.user)
        .select_related('tour', 'departure')
        .order_by('-created_at')
    )
    active_bookings = [b for b in bookings if b.status != 'cancelled']
    cancelled_bookings = [b for b in bookings if b.status == 'cancelled']
    wishlist_items = (
        WishlistItem.objects.filter(user=request.user)
        .select_related('tour')
        .order_by('-created_at')
    )
    return render(
        request,
        'tours/my_trips.html',
        {
            'active_bookings': active_bookings,
            'cancelled_bookings': cancelled_bookings,
            'wishlist_items': wishlist_items,
        },
    )


@login_required
@require_POST
def cancel_booking_view(request, reference_code):
    """Cancel a traveler's booking and restore any reserved departure spots."""
    with transaction.atomic():
        booking = get_object_or_404(
            Booking.objects.select_for_update(),
            reference_code=reference_code,
            user=request.user,
        )
        if booking.status == 'cancelled':
            messages.info(request, f'Booking {booking.reference_code} is already cancelled.')
        else:
            if booking.departure_id:
                dep = TourDeparture.objects.select_for_update().get(pk=booking.departure_id)
                dep.spots_left = min(dep.spots_total, dep.spots_left + booking.travelers)
                dep.save(update_fields=['spots_left'])
            booking.status = 'cancelled'
            booking.save(update_fields=['status'])
            messages.info(request, f'Booking {booking.reference_code} has been cancelled.')
    return redirect('my_trips')


@login_required
@require_POST
def toggle_wishlist_view(request, tour_id):
    """Add or remove a tour from the current user's wishlist."""
    tour = get_object_or_404(Tour, pk=tour_id, is_active=True)
    item, created = WishlistItem.objects.get_or_create(user=request.user, tour=tour)
    if not created:
        item.delete()
        saved = False
        msg = f'Removed "{tour.display_title}" from your saved trips.'
    else:
        saved = True
        msg = f'Saved "{tour.display_title}" to your wishlist.'

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'saved': saved, 'message': msg})

    messages.success(request, msg)
    next_url = _safe_next_url(request, default='')
    if next_url:
        return redirect(next_url)
    return redirect('tour_detail', slug=tour.slug)


@login_required
@require_POST
def submit_review_view(request, slug):
    """Create or update a traveler review for a tour."""
    tour = get_object_or_404(Tour, slug=slug, is_active=True)
    existing = TourReview.objects.filter(tour=tour, user=request.user).first()
    form = TourReviewForm(request.POST, instance=existing)
    if form.is_valid():
        review = form.save(commit=False)
        review.tour = tour
        review.user = request.user
        review.save()
        messages.success(request, 'Thank you! Your traveler review has been published.')
    else:
        messages.error(request, 'Please check your review fields and try again.')
    return redirect('tour_detail', slug=tour.slug)


class protected_view(LoginRequiredMixin, View):
    login_url = '/accounts/login/'
    redirect_field_name = 'next'

    def get(self, request):
        return render(request, 'registration/protected.html')


def contact_view(request):
    initial = {}
    tour_slug = request.GET.get('tour', '').strip()
    if tour_slug:
        tour = Tour.objects.filter(slug=tour_slug, is_active=True).first()
        if tour:
            initial['tour'] = tour
            initial['subject'] = f'Question about {tour.display_title}'
    if request.user.is_authenticated:
        initial.setdefault(
            'name',
            f'{request.user.first_name} {request.user.last_name}'.strip() or request.user.username,
        )
        initial.setdefault('email', request.user.email)

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            form.send_email()
            return redirect('contact_success')
    else:
        form = ContactForm(initial=initial)
    return render(request, 'tours/contact.html', {'form': form})


def contact_success_view(request):
    return render(request, 'tours/contact_success.html')
