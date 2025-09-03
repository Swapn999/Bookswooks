from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from recommender.models import UserPreference, ReadingList, RecentBooks, Book
from recommender.forms import UserPreferenceForm, ReadingListForm, RecentBooksForm, ShelfImageForm
from recommender.utils import create_book_features, recommend_books, process_shelf_image, match_books_to_database
import pandas as pd
import os

@login_required
def home(request):
    books = Book.objects.all()
    books_df = pd.DataFrame(list(books.values('title', 'author', 'genre')))
    feature_matrix, vectorizer = create_book_features(books_df)

    if request.method == 'POST':
        pref_form = UserPreferenceForm(request.POST)
        reading_form = ReadingListForm(request.POST)
        recent_form = RecentBooksForm(request.POST)
        image_form = ShelfImageForm(request.POST, request.FILES)

        if pref_form.is_valid():
            UserPreference.objects.update_or_create(
                user=request.user,
                defaults={
                    'preferred_genres': pref_form.cleaned_data['preferred_genres'],
                    'favorite_authors': pref_form.cleaned_data['favorite_authors']
                }
            )

        if reading_form.is_valid():
            book, _ = Book.objects.get_or_create(
                title=reading_form.cleaned_data['book_title'],
                author=reading_form.cleaned_data['book_author']
            )
            ReadingList.objects.create(user=request.user, book=book)

        if recent_form.is_valid():
            book, _ = Book.objects.get_or_create(
                title=recent_form.cleaned_data['book_title'],
                author=recent_form.cleaned_data['book_author']
            )
            RecentBooks.objects.create(user=request.user, book=book)

        if image_form.is_valid():
            image = image_form.cleaned_data['shelf_image']
            image_path = os.path.join('media', 'uploads', image.name)
            os.makedirs(os.path.dirname(image_path), exist_ok=True)
            with open(image_path, 'wb') as f:
                for chunk in image.chunks():
                    f.write(chunk)
            detected_texts = process_shelf_image(image_path)
            shelf_books = match_books_to_database(detected_texts)

        recommendations = recommend_books(request.user, books_df, feature_matrix, vectorizer)
        return render(request, 'home.html', {
            'pref_form': UserPreferenceForm(),
            'reading_form': ReadingListForm(),
            'recent_form': RecentBooksForm(),
            'image_form': ShelfImageForm(),
            'recommendations': recommendations
        })

    return render(request, 'home.html', {
        'pref_form': UserPreferenceForm(),
        'reading_form': ReadingListForm(),
        'recent_form': RecentBooksForm(),
        'image_form': ShelfImageForm()
    })