import pandas as pd
from recommender.models import UserPreference
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def create_book_features(books):
    # Combine genres and authors into a single text feature
    books['features'] = books['genre'] + ' ' + books['author']
    vectorizer = TfidfVectorizer(max_features=1000)
    feature_matrix = vectorizer.fit_transform(books['features'])
    return feature_matrix, vectorizer


def get_user_profile(user, books_df, vectorizer):
    # Combine user's preferred genres and favorite authors
    try:
        user_prefs = user.preference.preferred_genres  # Should work with OneToOneField
        if user.preference.favorite_authors:
            user_prefs += ' ' + user.preference.favorite_authors
    except UserPreference.DoesNotExist:
        user_prefs = ''  # Default to empty string if no preferences
    user_vector = vectorizer.transform([user_prefs])
    return user_vector

def recommend_books(user, books_df, feature_matrix, vectorizer, top_n=5):
    user_vector = get_user_profile(user, books_df, vectorizer)
    similarities = cosine_similarity(user_vector, feature_matrix).flatten()
    top_indices = similarities.argsort()[-top_n:][::-1]
    return books_df.iloc[top_indices][['title', 'author', 'genre']].to_dict('records')

import cv2
import pytesseract
from ultralytics import YOLO
from PIL import Image
import numpy as np

def process_shelf_image(image_path):
    # Load YOLOv5 model
    model = YOLO('yolov5s.pt')  # Small model for simplicity
    results = model(image_path)

    # Crop detected book regions (assuming books are detected as objects)
    image = cv2.imread(image_path)
    detected_books = []
    for result in results:
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            book_crop = image[y1:y2, x1:x2]
            # Convert to PIL Image for OCR
            pil_image = Image.fromarray(cv2.cvtColor(book_crop, cv2.COLOR_BGR2RGB))
            text = pytesseract.image_to_string(pil_image, config='--psm 6')
            detected_books.append(text.strip())

    return detected_books

from recommender.models import Book
from fuzzywuzzy import fuzz

def match_books_to_database(detected_texts):
    matched_books = []
    for text in detected_texts:
        for book in Book.objects.all():
            if fuzz.ratio(text.lower(), book.title.lower()) > 80 or \
               fuzz.ratio(text.lower(), book.author.lower()) > 80:
                matched_books.append(book)
    return matched_books