from django.contrib import admin
from movie.models import Movie, Review, Genre
from actor.models import Actor

class MovieAdmin(admin.ModelAdmin):
    filter_horizontal = ('Genre', 'Actors')
    list_display = ('Title', 'is_valid')
    list_editable = ('is_valid',)
    ordering = ['is_valid']

admin.site.register(Movie, MovieAdmin)
admin.site.register(Review)
admin.site.register(Genre)
admin.site.register(Actor)
