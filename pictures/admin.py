from django.contrib import admin
from .models import Movie, Seat, Booking, Genre, City, Venue

class SeatInline(admin.TabularInline):
    model = Seat
    extra = 0


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ('name', 'city')
    list_filter = ('city',)

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('name', 'display_genres', 'rating', 'date', 'venue', 'available_seats', 'total_seats')
    list_filter = ('venue__city', 'genres', 'date')
    search_fields = ('name', 'venue__name', 'venue__city__name')
    filter_horizontal = ('genres',)
    inlines = [SeatInline]
    fieldsets = (
        (None, {'fields': ('name', 'genres', 'rating', 'date', 'venue', 'poster')}),
        ('Seating', {'fields': ('total_seats', 'rows', 'columns')}),
    )

    def display_genres(self, obj):
        return ", ".join([g.name for g in obj.genres.all()])
    display_genres.short_description = 'Genres'

@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ('movie', 'row_char', 'seat_number', 'is_booked')
    list_filter = ('movie', 'is_booked')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_id', 'user', 'movie', 'customer_name', 'number_of_tickets')