from django.urls import path
from movie.views import index, search, pagination, movieDetails, genres, addMoviesToWatch, addMoviesWatched, Rate, AddMovie


urlpatterns = [
	path('', index, name='index'),
	path('search/', search, name='search'),
	path('add/', AddMovie, name='add-movie'),
	path('search/<query>/page/<page_number>', pagination, name='pagination'),
	path('<movie_id>', movieDetails, name='movie-details'),
	path('<movie_id>/addtomoviewatch', addMoviesToWatch, name='add-movies-to-watch'),
	path('<movie_id>/addmoviewatched', addMoviesWatched, name='add-movies-watched'),
	path('genre/<slug:genre_slug>', genres, name='genres'),
	path('<movie_id>/rate', Rate, name='rate-movie'),
]