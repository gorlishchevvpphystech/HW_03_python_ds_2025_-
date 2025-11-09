# Библиотеки, которые могут вам понадобиться
# При необходимости расширяйте список
import time
import requests
import schedule
import re
import json
from bs4 import BeautifulSoup


def get_book_data(book_url: str) -> dict:
    """
    Извлекает информацию о книге с страницы сайта Books to Scrape.

    Делаем HTTP-запрос к заданной URL-ссылке, парсим HTML-страницу и собираем все поля о книге.

    Args:
        book_url (str): Полный URL-адрес страницы книги на сайте Books to Scrape.
                         Должен быть валидной ссылкой на страницу конкретной книги.

    Returns:
        dict: Словарь с данными о книге. Ключи:
            - 'title' (str): название книги;
            - 'rating' (str): рейтинг книги (например, 'Three', 'Five');
            - 'availability' (str): число в наличии;
            - 'description' (str): описание книги;
            - 'product_type' (str): тип продукта;
            - 'price_excluding_tax' (str): цена без налога;
            - 'price_including_tax' (str): цена с налогом;
            - 'tax' (str): сумма налога;
            - 'category' (str): категория книги;
            - 'reviews' (str): количество отзывов.

        Если информации нет,  значение будет None.

    Raises:
        requests.RequestException: При ошибке выполнения HTTP-запроса.
        ValueError: Если страница не содержит ожидаемой структуры HTML.
    """

    # НАЧАЛО ВАШЕГО РЕШЕНИЯ
    try:
        response = requests.get(book_url)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Собираем название
        title_element = soup.find('h1')
        title = title_element.get_text(strip=True) if title_element else None

        # Собираем рейтинг
        rating_element = soup.find('p', class_='star-rating')
        rating = rating_element
        rating = rating_element.get('class') if rating_element else None
        rating = rating[1]

        # Собираем стоки
        availability_element = soup.find('p', class_='instock availability')
        availability = availability_element.get_text() if availability_element else None
        availability = re.sub(r'[^0-9]', '', availability)

        # Собираем описание
        description_element = soup.find('meta', attrs={'name': 'description'})
        description = description_element.get('content', '').strip() if description_element else None

        # Собираем таблицу
        product_info = {}
        table = soup.find('table', class_='table table-striped')
        if table:
            rows = table.find_all('tr')
            for row in rows:
                header = row.find('th').get_text(strip=True)
                value = row.find('td').get_text(strip=True)
                product_info[header.lower().replace(' ', '_')] = value

        book_data = {
            'title': title,
            'rating': rating,
            'availability': availability,
            'description': description,
            'product_type': product_info.get('product_type'),
            'price_excluding_tax': product_info.get('price_(excl._tax)'),
            'price_including_tax': product_info.get('price_(incl._tax)'),
            'tax': product_info.get('tax'),
            'category': product_info.get('category'),
            'reviews': product_info.get('number_of_reviews')
        }

        return book_data

    except requests.RequestException as e:
        raise requests.RequestException(f'Ошибка запроса к {book_url}: {e}')
    except Exception as e:
        raise ValueError(f'Ошибка при парсинге {book_url}: {e}')

    # КОНЕЦ ВАШЕГО РЕШЕНИЯ

def scrape_books(is_save=False):
    """
    Парсит информацию о книгах с сайта books.toscrape.com.

    Параметры:
    is_save (bool): если True, сохраняет собранные данные в файл books_data.txt

    Возвращает:
    dict: словарь с данными о книгах, где ключ — название книги, значение — словарь с полями:
        - title (str): название книги
        - остальные поля, возвращаемые функцией get_book_data()

    Исключения:
    requests.RequestException: при ошибке HTTP-запроса
    ValueError: при ошибке обработки данных
    IOError: при ошибке сохранения файла (если is_save=True)
    """

    # НАЧАЛО ВАШЕГО РЕШЕНИЯ

    # Узнаем число страниц
    try:
        response = requests.get('http://books.toscrape.com/catalogue/page-1.html')
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        pager = soup.find('ul', class_='pager')

        total_pages = pager.find('li', class_='current').get_text(strip=True).split(' ')[-1]

    except requests.RequestException as e:
        raise requests.RequestException(f'Ошибка запроса к http://books.toscrape.com/catalogue/page-1.html')
    except Exception as e:
        raise ValueError(f'Ошибка при получении числа страниц http://books.toscrape.com/catalogue/page-1.html')

    # Узнаем ссылки на книге на страницы
    book_links = []
    for page_num in range(1, int(total_pages) + 1):
        try:
            response = requests.get(f'http://books.toscrape.com/catalogue/page-{page_num}.html')
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            book_articles = soup.find_all('article', class_='product_pod')

            for article in book_articles:
                link = article.find('a')['href']
                url = 'http://books.toscrape.com/catalogue/' + link
                book_links.append(url)
        except requests.RequestException as e:
            raise requests.RequestException(f'Ошибка запроса к http://books.toscrape.com/catalogue/page-1.html')
        except Exception as e:
            raise ValueError(f'Ошибка при парсинге http://books.toscrape.com/catalogue/page-1.html')

    # Собираем книги
    books_dict = {}
    for book_link in book_links:
        data = get_book_data(book_link)
        books_dict[data['title']] = data

    # Сохраняем книги
    if is_save:
        try:
            with open('books_data.txt', 'w', encoding='utf-8') as f:
                json.dump(books_dict, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Ошибка при сохранении файла: {e}")

    return books_dict

    # КОНЕЦ ВАШЕГО РЕШЕНИЯ