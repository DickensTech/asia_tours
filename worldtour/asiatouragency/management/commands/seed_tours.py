from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from asiatouragency.models import Tour, TourDeparture, TourItineraryDay, TourReview


SAMPLE_TOURS = [
    {
        'title': 'Kyoto, Tokyo & Mount Fuji Cultural Trail',
        'slug': 'kyoto-tokyo-mount-fuji-cultural-trail',
        'origin_country': 'Singapore',
        'destination_country': 'Japan',
        'departure_city': 'Tokyo',
        'arrival_city': 'Osaka',
        'number_of_nights': 9,
        'price': 2890,
        'travel_style': 'cultural',
        'difficulty_level': 'easy',
        'max_group_size': 12,
        'min_age': 10,
        'languages': 'English, Japanese',
        'badge_label': 'Bestseller',
        'is_featured': True,
        'tagline': 'Bullet trains, cedar shrines, tea ceremonies & Hakone ryokan stays.',
        'summary': (
            'Experience Japan where centuries-old traditions meet neon-lit innovation. '
            'Walk beneath Kyoto vermilion torii gates at dawn, soak in mineral-rich Hakone hot springs '
            'with views of Mount Fuji, and explore Tokyo hidden alley food stalls with a local guide.'
        ),
        'highlights': (
            'Private morning tea ceremony in a historic Kyoto machiya\n'
            'Shinkansen bullet train ride from Tokyo to Kyoto\n'
            'Overnight stay in a traditional tatami ryokan with kaiseki dinner\n'
            'Guided street food walk through Osaka Dotonbori district\n'
            'Sunrise visit to Fushimi Inari Shrine before the crowds'
        ),
        'inclusions': (
            '9 nights boutique hotels & 1 traditional Hakone ryokan\n'
            'Daily breakfast plus 3 curated local dinners\n'
            '7-day Japan Rail Pass & airport transfers\n'
            'Dedicated bilingual Trip Leader throughout\n'
            'All temple, garden & museum entry fees'
        ),
        'exclusions': (
            'International flights to/from Japan\n'
            'Personal travel insurance\n'
            'Optional sumo morning practice visit\n'
            'Lunches and personal beverages'
        ),
        'image_url': 'https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=1200&q=80',
        'itinerary': [
            (1, 'Arrive in Tokyo & Shibuya Evening Walk', 'Tokyo', 'Meet your Trip Leader at our Shinjuku boutique hotel before an orientation stroll through Omoide Yokocho and Shibuya Crossing.', 'Welcome Dinner', 'Hotel Century Southern Tower'),
            (2, 'Asakusa Temples & Meiji Forest Shrine', 'Tokyo', 'Morning visit to Senso-ji Temple and Nakamise market, followed by peaceful Meiji Jingu and artisan coffee tasting in Omotesando.', 'Breakfast', 'Hotel Century Southern Tower'),
            (3, 'Hakone Open-Air Art & Onsen Ryokan', 'Hakone', 'Cruise Lake Ashi beneath Mount Fuji, ride the Owakudani ropeway, and unwind in cedar thermal baths before a seasonal kaiseki feast.', 'Breakfast, Dinner', 'Hakone Kowakien Ryokan'),
            (4, 'Shinkansen to Historic Kyoto & Gion', 'Kyoto', 'Board the bullet train west to Kyoto. Wander wooden teahouse lanes in Gion and spot geiko apprentices at dusk.', 'Breakfast', 'Cross Hotel Kyoto'),
            (5, 'Fushimi Inari, Bamboo Grove & Tea Ceremony', 'Kyoto', 'Early-morning hike through Fushimi Inari gates, Arashiyama bamboo paths, and an intimate matcha ceremony with a tea master.', 'Breakfast, Lunch', 'Cross Hotel Kyoto'),
            (6, 'Nara Deer Park & Todai-ji Great Buddha', 'Nara / Osaka', 'Day trip to ancient Nara before continuing to vibrant Osaka for takoyaki and street food along Dotonbori canal.', 'Breakfast, Farewell Dinner', 'Cross Hotel Osaka'),
        ],
    },
    {
        'title': 'Vietnam Heritage: Hanoi, Ha Long Bay & Hoi An',
        'slug': 'vietnam-heritage-hanoi-ha-long-hoi-an',
        'origin_country': 'Bangkok',
        'destination_country': 'Vietnam',
        'departure_city': 'Hanoi',
        'arrival_city': 'Ho Chi Minh City',
        'number_of_nights': 10,
        'price': 1740,
        'travel_style': 'culinary',
        'difficulty_level': 'easy',
        'max_group_size': 14,
        'min_age': 12,
        'languages': 'English, Vietnamese',
        'badge_label': 'Small Group',
        'is_featured': True,
        'tagline': 'Limestone karsts, lantern-lit river towns & unforgettable street cuisine.',
        'summary': (
            'Journey from northern Vietnam misty limestone bays to the warm lantern alleys of Hoi An '
            'and the bustling energy of Saigon. Designed for curious travelers who love architecture, '
            'history, and eating like a local.'
        ),
        'highlights': (
            'Overnight wooden junk boat cruise among Ha Long Bay emerald karsts\n'
            'Hanoi Old Quarter Vespa & street-food safari\n'
            'Hands-on riverside cooking class in Hoi An organic herb village\n'
            'Sunset cyclo ride through Hue Imperial Citadel\n'
            'Mekong Delta sampan boat excursion'
        ),
        'inclusions': (
            '9 nights boutique hotels & 1 night luxury bay cruise cabin\n'
            'Internal flights (Hanoi-Hue & Da Nang-Ho Chi Minh City)\n'
            'Daily breakfast, 3 lunches & 2 dinners\n'
            'Local English-speaking food & culture guides'
        ),
        'exclusions': (
            'International airfare & Vietnam e-visa fee\n'
            'Tipping for guides and drivers\n'
            'Personal laundry & spa treatments'
        ),
        'image_url': 'https://images.unsplash.com/photo-1528127269322-539801943592?auto=format&fit=crop&w=1200&q=80',
        'itinerary': [
            (1, 'Welcome to Hanoi Old Quarter', 'Hanoi', 'Airport pickup and afternoon coffee tasting overlooking Hoan Kiem Lake, followed by a traditional northern welcome dinner.', 'Welcome Dinner', 'La Siesta Classic'),
            (2, 'Ha Long Bay Emerald Sail', 'Ha Long Bay', 'Drive to the coast and board your private-balcony cabin vessel. Kayak hidden lagoons and dine under the stars.', 'Breakfast, Lunch, Dinner', 'Indochine Sail Cruise'),
            (3, 'Fly to Imperial Hue', 'Hue', 'Morning tai chi on deck before flying south to Vietnam former royal capital along the Perfume River.', 'Breakfast', 'Eldora Hotel Hue'),
            (4, 'Hai Van Pass to Hoi An Lantern Town', 'Hoi An', 'Scenic coastal drive over the Hai Van Pass with stops at Marble Mountains, arriving in UNESCO-listed Hoi An.', 'Breakfast, Lunch', 'Allegro Hoi An'),
            (5, 'Saigon Markets & Mekong Delta', 'Ho Chi Minh City', 'Morning flight south for coconut groves, floating waterways, and rooftop farewell drinks.', 'Breakfast, Farewell Dinner', 'Silverland Jolie Hotel'),
        ],
    },
    {
        'title': 'Thailand Island Hopping & Bangkok Street Eats',
        'slug': 'thailand-island-hopping-bangkok-street-eats',
        'origin_country': 'Kuala Lumpur',
        'destination_country': 'Thailand',
        'departure_city': 'Bangkok',
        'arrival_city': 'Phuket',
        'number_of_nights': 7,
        'price': 1390,
        'travel_style': 'island',
        'difficulty_level': 'easy',
        'max_group_size': 16,
        'min_age': 15,
        'languages': 'English, Thai',
        'badge_label': 'Best Value',
        'is_featured': True,
        'tagline': 'Longtail boats, turquoise Andaman coves & night market feasts.',
        'summary': (
            'Pair the golden spires and midnight woks of Bangkok with sun-drenched days island hopping '
            'across Krabi, Railay Beach, and Phi Phi Leh. Balanced itinerary with plenty of swim time.'
        ),
        'highlights': (
            'Bangkok Chinatown tuk-tuk night food tour\n'
            'Private longtail boat tour of Railay & Hong Island lagoons\n'
            'Snorkeling over coral gardens in the Andaman Sea\n'
            'Grand Palace & Wat Pho morning visit'
        ),
        'inclusions': (
            '7 nights beachfront & riverside 4-star stays\n'
            'Domestic flight from Bangkok to Krabi\n'
            'Daily breakfast & Andaman island picnic lunch\n'
            'National park marine fees & snorkel gear'
        ),
        'exclusions': (
            'International flights\n'
            'Evening drinks & optional scuba diving\n'
            'Travel insurance'
        ),
        'image_url': 'https://images.unsplash.com/photo-1552465011-b4e21bf6e79a?auto=format&fit=crop&w=1200&q=80',
        'itinerary': [
            (1, 'Bangkok Riverside Arrival & Night Markets', 'Bangkok', 'Settle in along the Chao Phraya River and hop into tuk-tuks for Michelin-recognized pad thai and mango sticky rice.', 'Dinner', 'Sala Arun Riverside'),
            (2, 'Grand Palace & Canal Longtail', 'Bangkok', 'Explore dazzling temple courtyards and quiet Bangkok klong canals before an evening flight to Krabi.', 'Breakfast', 'Aonang Cliff Resort'),
            (3, 'Four Islands & Railay Limestone Cliffs', 'Krabi', 'Swim through emerald caves, snorkel coral reefs, and watch sunset from Phra Nang beach.', 'Breakfast, Picnic Lunch', 'Aonang Cliff Resort'),
            (4, 'Phuket Old Town & Farewell Sunset', 'Phuket', 'Ferry across Phang Nga Bay to Phuket colorful Sino-Portuguese quarter for a coastal farewell dinner.', 'Breakfast, Farewell Dinner', 'The Slate Phuket'),
        ],
    },
    {
        'title': 'Bali Sanctuary: Ubud Rice Terraces & Nusa Penida',
        'slug': 'bali-sanctuary-ubud-rice-terraces-nusa-penida',
        'origin_country': 'Singapore',
        'destination_country': 'Indonesia',
        'departure_city': 'Denpasar',
        'arrival_city': 'Uluwatu',
        'number_of_nights': 6,
        'price': 1480,
        'travel_style': 'wellness',
        'difficulty_level': 'easy',
        'max_group_size': 12,
        'min_age': 16,
        'languages': 'English, Indonesian',
        'badge_label': 'Wellness Pick',
        'is_featured': False,
        'tagline': 'Jungle yoga pavilions, sacred water temples & dramatic cliffside beaches.',
        'summary': (
            'Recharge in Bali cultural heartland of Ubud before crossing to the rugged sea cliffs of '
            'Nusa Penida and Uluwatu. Includes daily movement, Balinese spa ritual, and farm-to-table dining.'
        ),
        'highlights': (
            'Sunrise walk along Campuhan Ridge & Tegalalang terraces\n'
            'Traditional Tirta Empul purification experience\n'
            'Speedboat excursion to Nusa Penida Kelingking cliffs\n'
            '60-minute Balinese botanical massage included'
        ),
        'inclusions': (
            '6 nights jungle resort & coastal cliff villas\n'
            'Daily tropical breakfast & 2 plant-forward dinners\n'
            'Private air-conditioned transfers & island speedboat\n'
            '1 Balinese spa treatment & morning yoga sessions'
        ),
        'exclusions': (
            'International flights to Bali\n'
            'Indonesian visa on arrival\n'
            'Personal surf lessons'
        ),
        'image_url': 'https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=1200&q=80',
        'itinerary': [
            (1, 'Ubud Jungle Check-in & Sound Bath', 'Ubud', 'Arrive into misty Ubud hills and ease travel fatigue with an evening gong sound meditation and organic dinner.', 'Dinner', 'Alaya Resort Ubud'),
            (2, 'Sacred Springs & Rice Terrace Walk', 'Ubud', 'Morning ridge walk followed by Balinese coffee roasting and Tirta Empul water temple rituals.', 'Breakfast, Lunch', 'Alaya Resort Ubud'),
            (3, 'Nusa Penida Reefs & Uluwatu Sunset', 'Nusa Penida / Uluwatu', 'Day cruise to snorkel alongside manta rays, then settle into Uluwatu for Kecak cliffside dance.', 'Breakfast, Farewell Dinner', 'Anantara Uluwatu'),
        ],
    },
    {
        'title': 'Nepal Annapurna Panorama & Pokhara Trek',
        'slug': 'nepal-annapurna-panorama-pokhara-trek',
        'origin_country': 'New Delhi',
        'destination_country': 'Nepal',
        'departure_city': 'Kathmandu',
        'arrival_city': 'Kathmandu',
        'number_of_nights': 8,
        'price': 1620,
        'travel_style': 'adventure',
        'difficulty_level': 'challenging',
        'max_group_size': 10,
        'min_age': 16,
        'languages': 'English, Nepali',
        'badge_label': 'Eco Certified',
        'is_featured': False,
        'tagline': 'Himalayan sunrise ridgelines, stone Gurung villages & alpine teahouses.',
        'summary': (
            'A rewarding Himalayan trek designed for fit travelers seeking sweeping Annapurna and '
            'Machhapuchhre vistas without extreme high-altitude camping. Supported by expert mountain guides and porters.'
        ),
        'highlights': (
            'Poon Hill sunrise overlooking 8,000-meter Himalayan peaks\n'
            'Warm hospitality in mountain stone teahouses\n'
            'Kathmandu UNESCO stupas & Boudhanath prayer wheels\n'
            'Lakeside recovery evening in scenic Pokhara'
        ),
        'inclusions': (
            '3 nights Kathmandu & Pokhara hotels, 5 nights mountain lodges\n'
            'All trekking permits (ACAP & TIMS) and domestic flight\n'
            'Certified Himalayan lead guide & porter support\n'
            'All meals while on the trek'
        ),
        'exclusions': (
            'Mandatory high-altitude travel insurance\n'
            'Nepal visa fee & personal trekking gear\n'
            'Hot showers/Wi-Fi in remote lodges'
        ),
        'image_url': 'https://images.unsplash.com/photo-1544735716-392fe2489ffa?auto=format&fit=crop&w=1200&q=80',
        'itinerary': [
            (1, 'Kathmandu Heritage & Gear Briefing', 'Kathmandu', 'Explore Boudhanath Stupa and meet your mountain guide for route briefing and dal bhat dinner.', 'Welcome Dinner', 'Kathmandu Guest House'),
            (2, 'Fly to Pokhara & Trek to Ulleri', 'Annapurna Foothills', 'Short mountain flight to Pokhara before starting up terraced hillsides to stone villages.', 'Breakfast, Lunch, Dinner', 'Mountain Teahouse'),
            (3, 'Ghorepani & Poon Hill Sunrise', 'Ghorepani', 'Climb rhododendron forests to Poon Hill at 3,210m for golden light across Dhaulagiri and Annapurna.', 'Breakfast, Lunch, Dinner', 'Mountain Teahouse'),
            (4, 'Return to Phewa Lake Pokhara', 'Pokhara', 'Descend through Ghandruk village and celebrate your trek by the tranquil waters of Pokhara.', 'Breakfast, Farewell Dinner', 'Temple Tree Resort'),
        ],
    },
    {
        'title': 'South Korea: Seoul Palaces, Gyeongju & Busan Coast',
        'slug': 'south-korea-seoul-palaces-gyeongju-busan',
        'origin_country': 'Tokyo',
        'destination_country': 'South Korea',
        'departure_city': 'Seoul',
        'arrival_city': 'Busan',
        'number_of_nights': 7,
        'price': 2350,
        'travel_style': 'family',
        'difficulty_level': 'easy',
        'max_group_size': 14,
        'min_age': 8,
        'languages': 'English, Korean',
        'badge_label': 'New 2026',
        'is_featured': False,
        'tagline': 'Royal hanok villages, KTX high-speed rail & vibrant coastal seafood markets.',
        'summary': (
            'Connect South Korea royal past with its sleek modern energy. From Seoul Gyeongbokgung Palace '
            'and Bukchon hanoks to ancient Silla tombs in Gyeongju and coastal cable cars in Busan.'
        ),
        'highlights': (
            'Guided hanok village & Gwangjang street-food tasting in Seoul\n'
            'DMZ observatory day excursion with historian guide\n'
            'UNESCO Bulguksa Temple & night-lit Donggung Palace in Gyeongju\n'
            'Gamcheon Culture Village & Jagalchi seafood market in Busan'
        ),
        'inclusions': (
            '7 nights centrally located 4-star hotels\n'
            'KTX high-speed train tickets & local metro T-money card\n'
            'Daily breakfast & Korean BBQ welcome feast\n'
            'All palace, museum & cable car admissions'
        ),
        'exclusions': (
            'International airfare\n'
            'K-ETA authorization fee if applicable\n'
            'Lunches and personal shopping'
        ),
        'image_url': 'https://images.unsplash.com/photo-1517154421773-0529f29ea451?auto=format&fit=crop&w=1200&q=80',
        'itinerary': [
            (1, 'Seoul Arrival & Insadong Tea Alley', 'Seoul', 'Check in near Myeongdong and enjoy an evening Korean BBQ feast with local specialties.', 'Welcome Dinner', 'Nine Tree Premier Insadong'),
            (2, 'Gyeongbokgung Palace & Gwangjang Market', 'Seoul', 'Watch the royal guard ceremony and sample bindaetteok pancakes at Korea oldest traditional market.', 'Breakfast, Lunch', 'Nine Tree Premier Insadong'),
            (3, 'KTX to Ancient Gyeongju', 'Gyeongju', 'Explore Silla Dynasty royal tumuli mounds and glowing palace ponds at twilight.', 'Breakfast', 'Lahan Select Gyeongju'),
            (4, 'Busan Coastal Sky Capsule & Gamcheon', 'Busan', 'Ride the pastel Haeundae coastal capsule train and wander hilltop murals overlooking the harbor.', 'Breakfast, Farewell Dinner', 'Shilla Stay Haeundae'),
        ],
    },
]


class Command(BaseCommand):
    help = 'Seed the database with realistic sample Asia tours, itineraries, departures, and reviews.'

    def handle(self, *args, **options):
        today = timezone.localdate()
        reviewer, _ = User.objects.get_or_create(
            username='elena_travels',
            defaults={'email': 'elena@example.com', 'first_name': 'Elena', 'last_name': 'Vance'},
        )
        reviewer_two, _ = User.objects.get_or_create(
            username='marcus_chen',
            defaults={'email': 'marcus@example.com', 'first_name': 'Marcus', 'last_name': 'Chen'},
        )

        created_count = 0
        for index, raw_data in enumerate(SAMPLE_TOURS):
            data = dict(raw_data)
            itinerary_rows = data.pop('itinerary')
            tour, created = Tour.objects.update_or_create(
                slug=data['slug'],
                defaults=data,
            )
            if created:
                created_count += 1

            for day_num, title, loc, desc, meals, hotel in itinerary_rows:
                TourItineraryDay.objects.update_or_create(
                    tour=tour,
                    day_number=day_num,
                    defaults={
                        'title': title,
                        'location': loc,
                        'description': desc,
                        'meals_included': meals,
                        'accommodation': hotel,
                    },
                )

            if not tour.departures.exists():
                for offset in (21, 49, 84):
                    start = today + timedelta(days=offset + index * 3)
                    end = start + timedelta(days=tour.number_of_nights)
                    TourDeparture.objects.create(
                        tour=tour,
                        start_date=start,
                        end_date=end,
                        spots_total=tour.max_group_size,
                        spots_left=max(3, tour.max_group_size - (offset % 5)),
                    )

            TourReview.objects.get_or_create(
                tour=tour,
                user=reviewer,
                defaults={
                    'rating': 5,
                    'title': f'Unforgettable journey through {tour.destination_country}',
                    'comment': (
                        'Everything from airport pickup to local food stops ran seamlessly. '
                        'Our Trip Leader knew every hidden alley and made the small group feel like family.'
                    ),
                    'travel_date': 'October 2026',
                },
            )
            TourReview.objects.get_or_create(
                tour=tour,
                user=reviewer_two,
                defaults={
                    'rating': 5 if index % 2 == 0 else 4,
                    'title': 'Well-paced itinerary with authentic stays',
                    'comment': (
                        'Great balance between guided cultural highlights and free time to explore independently. '
                        'Would happily book with Asia Tours again.'
                    ),
                    'travel_date': 'November 2026',
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {len(SAMPLE_TOURS)} Asia tours ({created_count} newly created) with itineraries, departures, and reviews.'
            )
        )
