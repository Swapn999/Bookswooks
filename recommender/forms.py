from django import forms
from recommender.models import Book

class UserPreferenceForm(forms.Form):
    preferred_genres = forms.CharField(max_length=500, help_text="Enter genres (e.g., Fiction, Mystery)")
    favorite_authors = forms.CharField(max_length=500, required=False)

class ReadingListForm(forms.Form):
    book_title = forms.CharField(max_length=200)
    book_author = forms.CharField(max_length=100)

class RecentBooksForm(forms.Form):
    book_title = forms.CharField(max_length=200)
    book_author = forms.CharField(max_length=100)

class ShelfImageForm(forms.Form):
    shelf_image = forms.ImageField()