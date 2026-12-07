from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from .models import Movie, Seat, Booking
from .serializers import MovieSerializer, SeatSerializer, BookingSerializer
from .utils import create_seats_for_movie, generate_qr_code

class MovieListAPI(generics.ListAPIView):
    queryset = Movie.objects.all().order_by('date')
    serializer_class = MovieSerializer
    permission_classes = [permissions.AllowAny]

class MovieDetailAPI(generics.RetrieveAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = [permissions.AllowAny]

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def movie_seats(request, movie_id):
    try:
        movie = Movie.objects.get(id=movie_id)
    except Movie.DoesNotExist:
        return Response({'error': 'Movie not found'}, status=404)
    create_seats_for_movie(movie)
    seats = Seat.objects.filter(movie=movie).order_by('row_char', 'seat_number')
    serializer = SeatSerializer(seats, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_booking_api(request):
    movie_id = request.data.get('movie_id')
    seat_ids = request.data.get('seat_ids', [])
    customer_name = request.data.get('customer_name', request.user.username)

    try:
        movie = Movie.objects.get(id=movie_id)
    except Movie.DoesNotExist:
        return Response({'error': 'Movie not found'}, status=404)

    seats = Seat.objects.filter(id__in=seat_ids, movie=movie, is_booked=False)
    if len(seats) != len(seat_ids):
        return Response({'error': 'Some seats are already booked'}, status=400)

    with transaction.atomic():
        booking = Booking.objects.create(
            user=request.user,
            movie=movie,
            customer_name=customer_name,
            number_of_tickets=len(seats)
        )
        for seat in seats:
            seat.is_booked = True
            seat.booked_by = booking
            seat.save()
        booking.seats.set(seats)
        movie.available_seats -= len(seats)
        movie.save()
        generate_qr_code(booking)
        serializer = BookingSerializer(booking)
        return Response(serializer.data, status=201)