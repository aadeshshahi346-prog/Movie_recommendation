from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseRedirect
from django.template import loader
from django.utils.text import slugify
from django.core.paginator import Paginator
from django.urls import reverse
from django.db.models import Avg

from movie.models import Movie, Genre, Review
from actor.models import Actor
from authy.models import Profile
from django.contrib.auth.models import User

from movie.forms import RateForm, MovieForm


try:
    import numpy as np
    from scipy.sparse import csr_matrix
    from sklearn.neighbors import NearestNeighbors
    KNN_AVAILABLE = True
except ImportError:
    KNN_AVAILABLE = False


# Create your views here.
def get_recommendations(user):

    if not KNN_AVAILABLE:
        return []

    reviews_qs = Review.objects.select_related('user', 'movie').values(
        'user_id', 'movie_id', 'rate'
    )
    if not reviews_qs.exists():
        return []

    # Collect unique user/movie ids and build index maps
    user_ids = sorted(set(r['user_id'] for r in reviews_qs))
    movie_ids = sorted(set(r['movie_id'] for r in reviews_qs))

    if user.id not in user_ids:
        # Current user has never rated anything — no recommendations
        return []

    user_idx = {uid: i for i, uid in enumerate(user_ids)}
    movie_idx = {mid: i for i, mid in enumerate(movie_ids)}

    # Build dense matrix then convert to sparse
    matrix = np.zeros((len(user_ids), len(movie_ids)), dtype=np.float32)
    for r in reviews_qs:
        matrix[user_idx[r['user_id']], movie_idx[r['movie_id']]] = r['rate']

    sparse_matrix = csr_matrix(matrix)

    # Need at least 2 users to find neighbors
    if len(user_ids) < 2:
        return []

    n_neighbors = min(6, len(user_ids))
    model = NearestNeighbors(algorithm='brute', metric='cosine')
    model.fit(sparse_matrix)

    current_row = user_idx[user.id]
    distances, suggestions = model.kneighbors(
        sparse_matrix[current_row], n_neighbors=n_neighbors
    )

    # Collect movie ids rated by similar users but NOT by the current user
    already_rated = set(
        r['movie_id'] for r in reviews_qs if r['user_id'] == user.id
    )
    recommended_movie_ids = []
    for neighbor_idx in suggestions[0][1:]:  # skip index 0 (self)
        neighbor_uid = user_ids[neighbor_idx]
        for r in reviews_qs:
            if r['user_id'] == neighbor_uid and r['movie_id'] not in already_rated:
                if r['movie_id'] not in recommended_movie_ids:
                    recommended_movie_ids.append(r['movie_id'])

    if not recommended_movie_ids:
        return []

    # Return valid Movie objects preserving recommendation order
    movie_map = {
        m.id: m
        for m in Movie.objects.filter(id__in=recommended_movie_ids, is_valid=True)
    }
    return [movie_map[mid] for mid in recommended_movie_ids if mid in movie_map]


def index(request):
    movies = Movie.objects.filter(is_valid=True)

    recommended_movies = []
    is_personalized = False

    if request.user.is_authenticated:
        recommended_movies = get_recommendations(request.user)
        if recommended_movies:
            is_personalized = True

    if not recommended_movies:
        # Cold start fallback: show some generic recommendations
        recommended_movies = Movie.objects.filter(is_valid=True).order_by('?')[:6]

    context = {
        'movie_data': movies,
        'recommended_movies': recommended_movies,
        'is_personalized': is_personalized,
    }

    return render(request, 'index.html', context)

def search(request):
    query = request.GET.get('q')

    if not query:
        return redirect('index')

    movies = Movie.objects.filter(
        Title__icontains=query,
        is_valid=True
    )

    paginator = Paginator(movies, 9)
    page_number = request.GET.get('page', 1)
    movie_data = paginator.get_page(page_number)

    context = {
        'query': query,
        'movie_data': movie_data,
        'page_number': page_number,
    }

    return render(request, 'search_results.html', context)

def pagination(request, query, page_number):
	movies = Movie.objects.filter(Title__icontains=query, is_valid=True)
	paginator = Paginator(movies, 9)
	page_number = int(page_number) + 1
	movie_data = paginator.get_page(page_number)

	context = {
		'query': query,
		'movie_data': movie_data,
		'page_number': page_number,
	}

	template = loader.get_template('search_results.html')

	return HttpResponse(template.render(context, request))

def movieDetails(request, movie_id):
	movie_data = get_object_or_404(Movie, id=movie_id, is_valid=True)
	reviews = Review.objects.filter(movie=movie_data)
	reviews_avg = reviews.aggregate(Avg('rate'))
	reviews_count = reviews.count()
	our_db = True

	has_rated = False
	if request.user.is_authenticated:
		has_rated = Review.objects.filter(movie=movie_data, user=request.user).exists()

	context = {
		'movie_data': movie_data,
		'reviews': reviews,
		'reviews_avg': reviews_avg,
		'reviews_count': reviews_count,
		'our_db': our_db,
		'has_rated': has_rated,
	}

	template = loader.get_template('movie_details.html')

	return HttpResponse(template.render(context, request))


def genres(request, genre_slug):
	genre = get_object_or_404(Genre, slug=genre_slug)
	movies = Movie.objects.filter(Genre=genre, is_valid=True)

	#Pagination
	paginator = Paginator(movies, 9)
	page_number = request.GET.get('page')
	movie_data = paginator.get_page(page_number)

	context = {
		'movie_data': movie_data,
		'genre': genre,
	}


	template = loader.get_template('genre.html')

	return HttpResponse(template.render(context, request))


@login_required
def addMoviesToWatch(request, movie_id):
	movie = get_object_or_404(Movie, id=movie_id)
	user = request.user
	profile = Profile.objects.get(user=user)

	profile.to_watch.add(movie)

	return HttpResponseRedirect(reverse('movie-details', args=[movie_id]))

@login_required
def addMoviesWatched(request, movie_id):
	movie = get_object_or_404(Movie, id=movie_id)
	user = request.user
	profile = Profile.objects.get(user=user)

	if profile.to_watch.filter(id=movie_id).exists():
		profile.to_watch.remove(movie)
		profile.watched.add(movie)
		
	else:
		profile.watched.add(movie)

	return HttpResponseRedirect(reverse('movie-details', args=[movie_id]))


@login_required
def Rate(request, movie_id):
	movie = get_object_or_404(Movie, id=movie_id)
	user = request.user

	if user.is_authenticated and Review.objects.filter(movie=movie, user=user).exists():
		return HttpResponseRedirect(reverse('movie-details', args=[movie_id]))

	if request.method == 'POST':
		form = RateForm(request.POST)
		if form.is_valid():
			rate = form.save(commit=False)
			rate.user = user
			rate.movie = movie
			rate.save()
			return HttpResponseRedirect(reverse('movie-details', args=[movie_id]))
	else:
		form = RateForm()

	template = loader.get_template('rate.html')

	context = {
		'form': form, 
		'movie': movie,
	}

	return HttpResponse(template.render(context, request))


@login_required
def AddMovie(request):
	if request.method == 'POST':
		form = MovieForm(request.POST, request.FILES)
		if form.is_valid():
			form.save()
			return HttpResponseRedirect(reverse('index'))
	else:
		form = MovieForm()

	template = loader.get_template('add_movie.html')

	context = {
		'form': form,
	}

	return HttpResponse(template.render(context, request))
