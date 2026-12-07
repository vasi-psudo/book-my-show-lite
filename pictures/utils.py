import qrcode
from io import BytesIO
from django.core.files import File
from .models import Seat

def generate_qr_code(booking):
    """Generate QR code image for a booking and attach to booking.qr_code"""
    data = (
        f"Movie Ticket\n"
        f"Booking ID: {booking.booking_id}\n"
        f"Movie: {booking.movie.name}\n"
        f"Showtime: {booking.movie.date}\n"
        f"Venue: {booking.movie.venue}\n"
        f"Tickets: {booking.number_of_tickets}\n"
        f"Name: {booking.customer_name}"
    )
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill='black', back_color='white')
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    filename = f"booking_{booking.booking_id}.png"
    booking.qr_code.save(filename, File(buffer), save=False)
    booking.save()

def create_seats_for_movie(movie):
    """Automatically create Seat objects for a movie if they don't exist"""
    if Seat.objects.filter(movie=movie).exists():
        return
    for row_idx in range(movie.rows):
        row_char = chr(ord('A') + row_idx)
        for col in range(1, movie.columns + 1):
            Seat.objects.create(movie=movie, row_char=row_char, seat_number=col)