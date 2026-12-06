from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('tours/', views.tour_list_view, name='tour_list'),
    path('tours/<slug:slug>/', views.tour_detail_view, name='tour_detail'),
    path('tours/<slug:slug>/book/', views.book_tour_view, name='book_tour'),
    path('tours/<slug:slug>/review/', views.submit_review_view, name='submit_review'),
    path('bookings/<str:reference_code>/', views.booking_confirmation_view, name='booking_confirmation'),
    path('bookings/<str:reference_code>/cancel/', views.cancel_booking_view, name='cancel_booking'),
    path('my-trips/', views.my_trips_view, name='my_trips'),
    path('wishlist/toggle/<int:tour_id>/', views.toggle_wishlist_view, name='toggle_wishlist'),
    path('contact/', views.contact_view, name='contact'),
    path('contact/success/', views.contact_success_view, name='contact_success'),
    path('register/', views.register_view, name='register'),
    path('accounts/login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('protected/', views.protected_view.as_view(), name='protected'),
]
