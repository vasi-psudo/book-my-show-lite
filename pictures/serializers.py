from rest_framework import serializers
from .models import Movie, Seat, Booking, Genre

class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name']

class MovieSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True, read_only=True)
    available_seats = serializers.IntegerField(read_only=True)

    class Meta:
        model = Movie
        fields = ['id', 'name', 'date', 'venue', 'poster', 'genres', 'rating', 'total_seats', 'available_seats']

class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = ['id', 'row_char', 'seat_number', 'is_booked']

class BookingSerializer(serializers.ModelSerializer):
    seats = SeatSerializer(many=True, read_only=True)
    movie = MovieSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = ['booking_id', 'movie', 'seats', 'customer_name', 'number_of_tickets', 'booked_at', 'qr_code']
        read_only_fields = ['booking_id', 'booked_at', 'qr_code']