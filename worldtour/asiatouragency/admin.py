from django.contrib import admin

from .models import (
    Booking,
    ContactInquiry,
    Tour,
    TourDeparture,
    TourItineraryDay,
    TourReview,
    WishlistItem,
)


class TourItineraryDayInline(admin.TabularInline):
    model = TourItineraryDay
    extra = 1
    fields = ('day_number', 'title', 'location', 'meals_included', 'accommodation', 'description')


class TourDepartureInline(admin.TabularInline):
    model = TourDeparture
    extra = 1
    fields = ('start_date', 'end_date', 'spots_total', 'spots_left', 'price_override', 'is_active')


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = (
        'display_title',
        'destination_country',
        'travel_style',
        'number_of_nights',
        'price',
        'is_featured',
        'is_active',
    )
    list_filter = ('destination_country', 'travel_style', 'difficulty_level', 'is_featured', 'is_active')
    search_fields = ('title', 'origin_country', 'destination_country', 'tagline', 'summary')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('price', 'is_featured', 'is_active')
    inlines = [TourItineraryDayInline, TourDepartureInline]
    fieldsets = (
        ('Core Tour Details', {
            'fields': (
                'title', 'slug', 'tagline', 'badge_label',
                ('origin_country', 'destination_country'),
                ('departure_city', 'arrival_city'),
                ('number_of_nights', 'price'),
            )
        }),
        ('Classification & Capacity', {
            'fields': (
                ('travel_style', 'difficulty_level'),
                ('max_group_size', 'min_age', 'languages'),
                ('is_featured', 'is_active'),
                'image_url',
            )
        }),
        ('Editorial Content', {
            'fields': ('summary', 'highlights', 'inclusions', 'exclusions'),
        }),
    )


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'reference_code',
        'tour',
        'user',
        'travelers',
        'total_price',
        'status',
        'created_at',
    )
    list_filter = ('status', 'created_at', 'tour__destination_country')
    search_fields = ('reference_code', 'full_name', 'email', 'user__username', 'tour__title')
    readonly_fields = ('reference_code', 'unit_price', 'total_price', 'created_at')
    list_editable = ('status',)


@admin.register(TourReview)
class TourReviewAdmin(admin.ModelAdmin):
    list_display = ('tour', 'user', 'rating', 'title', 'travel_date', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('tour__title', 'user__username', 'title', 'comment')


@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'tour', 'created_at')
    search_fields = ('user__username', 'tour__title')


@admin.register(ContactInquiry)
class ContactInquiryAdmin(admin.ModelAdmin):
    list_display = ('subject', 'name', 'email', 'tour', 'is_resolved', 'created_at')
    list_filter = ('is_resolved', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    list_editable = ('is_resolved',)


admin.site.site_header = 'Asia Tour Agency Administration'
admin.site.site_title = 'Asia Tours Admin'
admin.site.index_title = 'Operations & Catalog Management'
