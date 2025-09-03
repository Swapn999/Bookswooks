from django.db import models
from django.contrib.auth.models import User

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    genre = models.CharField(max_length=100)
    average_rating = models.FloatField(null=True, blank=True, default=None)
    isbn = models.CharField(max_length=13, unique=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Preferences"

class UserPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,related_name='preference')
    preferred_genres = models.CharField(max_length=500)  # Comma-separated genres
    favorite_authors = models.CharField(max_length=500, null=True, blank=True)

class ReadingList(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    added_date = models.DateTimeField(auto_now_add=True)

class RecentBooks(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    read_date = models.DateTimeField(auto_now_add=True)