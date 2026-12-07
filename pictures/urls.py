from django.urls import path
from . import views
from . import api_views
from rest_framework.authtoken.views import obtain_auth_token
from django.contrib.auth import views as auth_views

app_name = 'pictures'
urlpatterns = [
    path('', views.movie_list, name='movie_list'),
    path('seat-map/<int:movie_id>/', views.seat_map, name='seat_map'),
    path('book-seats/<int:movie_id>/', views.book_seats, name='book_seats'),
    path('confirmation/<uuid:booking_id>/', views.booking_confirmation, name='booking_confirmation'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='pictures/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('api/movies/', api_views.MovieListAPI.as_view(), name='api_movies'),
    path('api/movies/<int:pk>/', api_views.MovieDetailAPI.as_view(), name='api_movie_detail'),
    path('api/movies/<int:movie_id>/seats/', api_views.movie_seats, name='api_movie_seats'),
    path('api/book/', api_views.create_booking_api, name='api_book'),
    path('checkout/<int:movie_id>/', views.checkout, name='checkout'),
    path('api/token/', obtain_auth_token, name='api_token'),
    path('set-location/', views.set_location, name='set_location'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel-booking/<uuid:booking_id>/', views.cancel_booking, name='cancel_booking'),
]