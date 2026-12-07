from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.db import transaction
from .models import Movie, Seat, Booking
from .forms import SeatSelectionForm, SignUpForm
from .utils import generate_qr_code, create_seats_for_movie
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.contrib.auth.decorators import login_required
from django.utils import timezone



@login_required
def checkout(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    selected_seats = request.session.get('selected_seats', [])  # store seats before payment
    if not selected_seats:
        messages.error(request, "No seats selected.")
        return redirect('pictures:seat_map', movie_id=movie.id)

    if request.method == 'POST':
        # Mock payment – always successful
        # In real app: integrate Stripe/Razorpay
        payment_success = True   # mock

        if payment_success:
            with transaction.atomic():
                seats = Seat.objects.filter(id__in=selected_seats, is_booked=False)
                if len(seats) != len(selected_seats):
                    messages.error(request, "Some seats were just taken. Please reselect.")
                    return redirect('pictures:seat_map', movie_id=movie.id)

                booking = Booking.objects.create(
                    user=request.user,
                    movie=movie,
                    customer_name=request.user.username,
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

                # Send email confirmation
                subject = f"Your booking {booking.booking_id} - {movie.name}"
                html_message = render_to_string('pictures/email_booking_confirmation.html', {'booking': booking})
                plain_message = strip_tags(html_message)
                send_mail(
                    subject,
                    plain_message,
                    settings.DEFAULT_FROM_EMAIL,
                    [request.user.email],
                    html_message=html_message,
                    fail_silently=False,
                )
                messages.success(request, f"Booking confirmed! QR sent to {request.user.email}")
                return redirect('pictures:booking_confirmation', booking_id=booking.booking_id)
        else:
            messages.error(request, "Payment failed. Try again.")
            return redirect('pictures:seat_map', movie_id=movie.id)

    # GET: show payment summary
    seats = Seat.objects.filter(id__in=selected_seats)
    total_price = len(seats) * 150  # mock price $15 per seat
    return render(request, 'pictures/checkout.html', {'movie': movie, 'seats': seats, 'total': total_price})

def movie_list(request):
    query = request.GET.get('q')
    movies = Movie.objects.all().order_by('date')
    
    location = request.session.get('user_location')
    if location and location != 'All Cities':
        movies = movies.filter(venue__city__name=location)
    
    if query:
        movies = movies.filter(name__icontains=query)
    return render(request, 'pictures/movie_list.html', {'movies': movies})

def seat_map(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    create_seats_for_movie(movie)
    seats = Seat.objects.filter(movie=movie).order_by('row_char', 'seat_number')
    rows = {}
    for seat in seats:
        rows.setdefault(seat.row_char, []).append(seat)

    if request.method == 'POST':
        # Get currently available seats (exclude already booked)
        available_seats = Seat.objects.filter(movie=movie, is_booked=False)
        form = SeatSelectionForm(request.POST, seats=available_seats)
        if form.is_valid():
            selected_seat_ids = form.cleaned_data['selected_seats']
            # Save selected seat IDs in session
            request.session['selected_seats'] = selected_seat_ids
            return redirect('pictures:checkout', movie_id=movie.id)
        else:
            messages.error(request, "Please select at least one seat.")
    else:
        form = SeatSelectionForm(seats=Seat.objects.filter(movie=movie, is_booked=False))

    return render(request, 'pictures/seat_map.html', {
        'movie': movie,
        'rows': rows,
        'form': form,
    })

@login_required
def book_seats(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    create_seats_for_movie(movie)
    available_seats = Seat.objects.filter(movie=movie, is_booked=False)

    if request.method == 'POST':
        form = SeatSelectionForm(request.POST, seats=available_seats)
        if form.is_valid():
            selected_seat_ids = form.cleaned_data['selected_seats']
            selected_seats = Seat.objects.filter(id__in=selected_seat_ids, is_booked=False)
            if len(selected_seats) != len(selected_seat_ids):
                messages.error(request, "Some seats were just booked. Please reselect.")
                return redirect('pictures:seat_map', movie_id=movie.id)

            with transaction.atomic():
                booking = Booking.objects.create(
                    user=request.user,
                    movie=movie,
                    customer_name=request.user.username,
                    number_of_tickets=len(selected_seats)
                )
                for seat in selected_seats:
                    seat.is_booked = True
                    seat.booked_by = booking
                    seat.save()
                booking.seats.set(selected_seats)
                movie.available_seats -= len(selected_seats)
                movie.save()
                generate_qr_code(booking)
                messages.success(request, f"Booking successful! {len(selected_seats)} seat(s) booked.")
                return redirect('pictures:booking_confirmation', booking_id=booking.booking_id)
    else:
        form = SeatSelectionForm(seats=available_seats)

    return render(request, 'pictures/book_seats.html', {
        'movie': movie,
        'form': form,
        'available_seats': available_seats
    })

def booking_confirmation(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)
    return render(request, 'pictures/booking_confirmation.html', {'booking': booking})

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created! You can now book tickets.")
            return redirect('pictures:movie_list')
    else:
        form = SignUpForm()
    return render(request, 'pictures/signup.html', {'form': form})


def set_location(request):
    if request.method == 'POST':
        location = request.POST.get('location')
        if location:
            request.session['user_location'] = location
    # Redirect back to the page the user came from
    return redirect(request.META.get('HTTP_REFERER', 'pictures:movie_list'))



@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booked_at')
    return render(request, 'pictures/my_bookings.html', {
        'bookings': bookings,
        'now': timezone.now()          # <-- add this line
    })



@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    
    # Prevent cancellation if showtime has already passed
    if booking.movie.date < timezone.now():
        messages.error(request, "You cannot cancel a booking for a past show.")
        return redirect('pictures:my_bookings')
    
    if booking.status == 'cancelled':
        messages.warning(request, "This booking is already cancelled.")
        return redirect('pictures:my_bookings')
    
    with transaction.atomic():
        # Free all seats
        for seat in booking.seats.all():
            seat.is_booked = False
            seat.booked_by = None
            seat.save()
        
        # Update movie available seats
        movie = booking.movie
        movie.available_seats += booking.number_of_tickets
        movie.save()
        
        # Mark booking as cancelled
        booking.status = 'cancelled'
        booking.save()
    
    messages.success(request, f"Booking {booking.booking_id} has been cancelled. Seats are now available for others.")
    return redirect('pictures:my_bookings')