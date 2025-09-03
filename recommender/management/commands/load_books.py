import pandas as pd
from django.core.management.base import BaseCommand
from recommender.models import Book

class Command(BaseCommand):
    help = 'Load books from CSV into database'

    def handle(self, *args, **kwargs):
        df = pd.read_csv('books103.csv')
        for _, row in df.iterrows():
            isbn_value = row.get('isbn', None)
            if isbn_value:
                book, created = Book.objects.get_or_create(
                    isbn=isbn_value,
                    defaults={
                        'title': row['title'],
                        'author': row['authors'],
                        'genre': row.get('genre', 'Unknown'),
                        'average_rating': row.get('average_rating', 0.0),
                    }
                )
            else:
                # Handle rows without an ISBN if applicable
                self.stdout.write(self.style.WARNING(f'Skipping book with missing ISBN: {row["title"]}'))
        self.stdout.write(self.style.SUCCESS('Books loaded successfully'))
