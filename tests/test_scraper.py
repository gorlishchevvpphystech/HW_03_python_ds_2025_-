import pytest
from scraper import get_book_data, scrape_books
import requests
from unittest.mock import patch


# Тест для проверки структуры словаря get_book_data
def test_get_book_data_structure():
    url = 'http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html'
    book_data = get_book_data(url)

    # Проверяем наличие всех ключей
    expected_keys = {
        'title', 'rating', 'availability', 'description',
        'product_type', 'price_excluding_tax', 'price_including_tax',
        'tax', 'category', 'reviews'
    }
    assert set(book_data.keys()) == expected_keys


# Тест для проверки типов ключей get_book_data
def test_get_book_data():
    url = 'http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html'
    book_data = get_book_data(url)

    # Проверяем типы данных
    assert isinstance(book_data['title'], str)
    assert isinstance(book_data['rating'], str)
    assert isinstance(book_data['availability'], str)
    assert isinstance(book_data['description'], str)
    assert isinstance(book_data['product_type'], str)
    assert isinstance(book_data['price_excluding_tax'], str)
    assert isinstance(book_data['price_including_tax'], str)
    assert isinstance(book_data['tax'], str)
    assert isinstance(book_data['reviews'], str)

# Тест для проверки числа ключей get_book_data
def test_get_len_data():
    url = 'http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html'
    book_data = get_book_data(url)
    # Проверяем количество данных
    assert len(book_data)==10


