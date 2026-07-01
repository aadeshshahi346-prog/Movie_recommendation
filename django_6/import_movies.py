import csv
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'imdb_clone.settings')
django.setup()

from movie.models import Movie, Genre
from actor.models import Actor
from django.utils.text import slugify

# OPTIONAL: clear old data
Movie.objects.all().delete()
Genre.objects.all().delete()
Actor.objects.all().delete()

with open('movies_500_realistic.csv', encoding='utf-8') as f:
    reader = csv.DictReader(f)

    for row in reader:
        movie = Movie.objects.create(
            Title=row['Title'],
            Rated=row['Rated'],
            Released=row['Released'],
            Runtime=row['Runtime'],
            Director=row['Director'],
            Writer=row['Writer'],
            Plot=row['Plot'],
            Language=row['Language'],
            Country=row['Country'],
        )

        # Genres
        genres = [g.strip() for g in row['Genres'].split(',')]
        for g in genres:
            genre_obj, _ = Genre.objects.get_or_create(
                title=g,
                defaults={'slug': slugify(g)}
            )
            movie.Genre.add(genre_obj)

        # Actors
        actors = [a.strip() for a in row['Actors'].split(',')]
        for a in actors:
            actor_obj, _ = Actor.objects.get_or_create(name=a)
            movie.Actors.add(actor_obj)

print("✅ Import completed successfully!")