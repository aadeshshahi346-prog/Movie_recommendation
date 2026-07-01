from django.db import models
from actor.models import Actor

from django.utils.text import slugify
from django.urls import reverse

from django.contrib.auth.models import User
# Create your models here.

class Genre(models.Model):
	title = models.CharField(max_length=25)
	slug = models.SlugField(null=False, unique=True)

	def get_absolute_url(self):
		return reverse('genres', args=[self.slug])

	def __str__(self):
		return self.title

	def save(self, *args, **kwargs):
		if not self.slug:
			self.title.replace(" ", "")
			self.slug = slugify(self.title)
		return super().save(*args, **kwargs)

class Movie(models.Model):
	Title = models.CharField(max_length=200)
	Rated = models.CharField(max_length=10, blank=True)
	Released = models.CharField(max_length=25, blank=True)
	Runtime = models.CharField(max_length=25, blank=True)
	Genre = models.ManyToManyField(Genre, blank=True)
	Director = models.CharField(max_length=100, blank=True)
	Writer = models.CharField(max_length=300, blank=True)
	Actors = models.ManyToManyField(Actor, blank=True)
	Plot = models.CharField(max_length=900, blank=True)
	Language = models.CharField(max_length=300, blank=True)
	Country = models.CharField(max_length=100, blank=True)
	Poster = models.ImageField(upload_to='movies', blank=True)
	is_valid = models.BooleanField(default=False)

	def __str__(self):
		return self.Title

	def save(self, *args, **kwargs):
		return super().save(*args, **kwargs)


RATE_CHOICES = [
	(1, '1 - Trash'),
	(2, '2 - Horrible'),
	(3, '3 - Terrible'),
	(4, '4 - Bad'),
	(5, '5 - OK'),
	(6, '6 - Watchable'),
	(7, '7 - Good'),
	(8, '8 - Very Good'),
	(9, '9 - Perfect'),
	(10, '10 - Master Piece'), 
]


class Review(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
	date = models.DateTimeField(auto_now_add=True)
	text = models.TextField(max_length=3000, blank=True)
	rate = models.PositiveSmallIntegerField(choices=RATE_CHOICES)
	likes = models.PositiveIntegerField(default=0)
	unlikes = models.PositiveIntegerField(default=0)

	def __str__(self):
		return self.user.username

class Likes(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_like')
	type_like = models.PositiveSmallIntegerField()
	review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='review_like')