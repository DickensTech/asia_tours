import django.core.validators
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models
from django.utils.text import slugify


def populate_existing_tour_slugs(apps, schema_editor):
    Tour = apps.get_model('asiatouragency', 'Tour')
    for tour in Tour.objects.all().order_by('id'):
        if not tour.slug:
            base = slugify(tour.title or f"{tour.destination_country}-discovery") or f"tour-{tour.id}"
            candidate = f"{base[:180]}-{tour.id}"
            tour.slug = candidate
            tour.save(update_fields=['slug'])


class Migration(migrations.Migration):

    dependencies = [
        ('asiatouragency', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='tour',
            options={'ordering': ['-is_featured', '-created_at', 'id']},
        ),
        migrations.AddField(
            model_name='tour',
            name='arrival_city',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AddField(
            model_name='tour',
            name='badge_label',
            field=models.CharField(blank=True, default='', max_length=40),
        ),
        migrations.AddField(
            model_name='tour',
            name='created_at',
            field=models.DateTimeField(default=django.utils.timezone.now),
        ),
        migrations.AddField(
            model_name='tour',
            name='departure_city',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AddField(
            model_name='tour',
            name='difficulty_level',
            field=models.CharField(
                choices=[
                    ('easy', 'Easy / Relaxed'),
                    ('moderate', 'Moderate'),
                    ('challenging', 'Active / Challenging'),
                ],
                default='moderate',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='tour',
            name='exclusions',
            field=models.TextField(blank=True, default='', help_text='Enter one excluded item per line.'),
        ),
        migrations.AddField(
            model_name='tour',
            name='highlights',
            field=models.TextField(blank=True, default='', help_text='Enter one highlight per line.'),
        ),
        migrations.AddField(
            model_name='tour',
            name='image_url',
            field=models.URLField(blank=True, default='', max_length=500),
        ),
        migrations.AddField(
            model_name='tour',
            name='inclusions',
            field=models.TextField(blank=True, default='', help_text='Enter one included item per line.'),
        ),
        migrations.AddField(
            model_name='tour',
            name='is_active',
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name='tour',
            name='is_featured',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='tour',
            name='languages',
            field=models.CharField(default='English', max_length=120),
        ),
        migrations.AddField(
            model_name='tour',
            name='max_group_size',
            field=models.PositiveIntegerField(default=14),
        ),
        migrations.AddField(
            model_name='tour',
            name='min_age',
            field=models.PositiveIntegerField(default=12),
        ),
        migrations.AddField(
            model_name='tour',
            name='slug',
            field=models.SlugField(blank=True, max_length=200, null=True),
        ),
        migrations.AddField(
            model_name='tour',
            name='summary',
            field=models.TextField(blank=True, default=''),
        ),
        migrations.AddField(
            model_name='tour',
            name='tagline',
            field=models.CharField(blank=True, default='', max_length=220),
        ),
        migrations.AddField(
            model_name='tour',
            name='title',
            field=models.CharField(blank=True, default='', max_length=180),
        ),
        migrations.AddField(
            model_name='tour',
            name='travel_style',
            field=models.CharField(
                choices=[
                    ('cultural', 'Cultural & Heritage'),
                    ('adventure', 'Adventure & Trekking'),
                    ('culinary', 'Culinary & Street Food'),
                    ('wellness', 'Wellness & Retreat'),
                    ('island', 'Island & Coastal'),
                    ('family', 'Family Discovery'),
                ],
                default='cultural',
                max_length=40,
            ),
        ),
        migrations.RunPython(populate_existing_tour_slugs, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='tour',
            name='slug',
            field=models.SlugField(blank=True, max_length=200, null=True, unique=True),
        ),
        migrations.CreateModel(
            name='ContactInquiry',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100)),
                ('email', models.EmailField(max_length=254)),
                ('subject', models.CharField(blank=True, default='General Inquiry', max_length=160)),
                ('message', models.TextField()),
                ('is_resolved', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
                (
                    'tour',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='inquiries',
                        to='asiatouragency.tour',
                    ),
                ),
            ],
            options={
                'verbose_name_plural': 'Contact inquiries',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='TourDeparture',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start_date', models.DateField()),
                ('end_date', models.DateField()),
                ('spots_total', models.PositiveIntegerField(default=14)),
                ('spots_left', models.PositiveIntegerField(default=14)),
                (
                    'price_override',
                    models.PositiveIntegerField(
                        blank=True,
                        help_text='Optional seasonal per-person price override in USD.',
                        null=True,
                    ),
                ),
                ('is_active', models.BooleanField(default=True)),
                (
                    'tour',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='departures',
                        to='asiatouragency.tour',
                    ),
                ),
            ],
            options={
                'ordering': ['start_date'],
            },
        ),
        migrations.CreateModel(
            name='Booking',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('reference_code', models.CharField(editable=False, max_length=24, unique=True)),
                ('preferred_date', models.DateField(blank=True, null=True)),
                (
                    'travelers',
                    models.PositiveIntegerField(
                        default=1,
                        validators=[
                            django.core.validators.MinValueValidator(1),
                            django.core.validators.MaxValueValidator(20),
                        ],
                    ),
                ),
                ('unit_price', models.PositiveIntegerField()),
                ('total_price', models.PositiveIntegerField()),
                ('full_name', models.CharField(max_length=120)),
                ('email', models.EmailField(max_length=254)),
                ('phone', models.CharField(blank=True, default='', max_length=40)),
                ('special_requests', models.TextField(blank=True, default='')),
                (
                    'status',
                    models.CharField(
                        choices=[
                            ('confirmed', 'Confirmed'),
                            ('pending', 'Pending Review'),
                            ('cancelled', 'Cancelled'),
                        ],
                        default='confirmed',
                        max_length=20,
                    ),
                ),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
                (
                    'tour',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='bookings',
                        to='asiatouragency.tour',
                    ),
                ),
                (
                    'user',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='bookings',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    'departure',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='bookings',
                        to='asiatouragency.tourdeparture',
                    ),
                ),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='TourItineraryDay',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('day_number', models.PositiveIntegerField()),
                ('title', models.CharField(max_length=180)),
                ('location', models.CharField(blank=True, default='', max_length=120)),
                ('description', models.TextField()),
                ('meals_included', models.CharField(blank=True, default='', max_length=100)),
                ('accommodation', models.CharField(blank=True, default='', max_length=150)),
                (
                    'tour',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='itinerary_days',
                        to='asiatouragency.tour',
                    ),
                ),
            ],
            options={
                'ordering': ['day_number'],
                'constraints': [
                    models.UniqueConstraint(fields=('tour', 'day_number'), name='unique_tour_day_number'),
                ],
            },
        ),
        migrations.CreateModel(
            name='TourReview',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                (
                    'rating',
                    models.PositiveSmallIntegerField(
                        validators=[
                            django.core.validators.MinValueValidator(1),
                            django.core.validators.MaxValueValidator(5),
                        ],
                    ),
                ),
                ('title', models.CharField(max_length=140)),
                ('comment', models.TextField()),
                ('travel_date', models.CharField(blank=True, default='', max_length=40)),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
                (
                    'tour',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='reviews',
                        to='asiatouragency.tour',
                    ),
                ),
                (
                    'user',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='tour_reviews',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                'ordering': ['-created_at'],
                'constraints': [
                    models.UniqueConstraint(fields=('tour', 'user'), name='unique_review_per_user_tour'),
                ],
            },
        ),
        migrations.CreateModel(
            name='WishlistItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
                (
                    'tour',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='wishlisted_by',
                        to='asiatouragency.tour',
                    ),
                ),
                (
                    'user',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='wishlist_items',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                'ordering': ['-created_at'],
                'constraints': [
                    models.UniqueConstraint(fields=('user', 'tour'), name='unique_wishlist_user_tour'),
                ],
            },
        ),
    ]
