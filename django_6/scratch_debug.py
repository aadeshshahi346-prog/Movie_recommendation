from movie.models import Review, Movie
from django.contrib.auth.models import User
from movie.views import get_recommendations

try:
    kevin = User.objects.get(username='Kevin123')
    print("User found:", kevin.username)
    
    # Print Kevin's reviews
    kevin_reviews = Review.objects.filter(user=kevin)
    print("Kevin's reviews:")
    if kevin_reviews.exists():
        for r in kevin_reviews:
            print(f"  - {r.movie.Title}: {r.rate}")
    else:
        print("  None")
        
    # Get recommendations
    recs = get_recommendations(kevin)
    print("Recommendations for Kevin123:", [m.Title for m in recs])
    
    # Print other users' reviews to see overlap
    print("\nAll other reviews:")
    for r in Review.objects.exclude(user=kevin):
        print(f"  - {r.user.username} rated {r.movie.Title}: {r.rate}")
        
except User.DoesNotExist:
    print("User Kevin123 does not exist.")
