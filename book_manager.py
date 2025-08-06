"""
Book Manager Module
==================

Data Structure: Dictionary of Categories -> List of Book Dictionaries
--------------------------------------------------------------------
- Structure: {category: [book1, book2, ...], category2: [book3, ...]}
- Why this structure? 
  * Fast category-based operations (O(1) category lookup)
  * Natural grouping for library organization
  * Easy to add/remove books within categories
  * Simple JSON serialization

Search Methods:
--------------
- Linear Search: Used for finding books by title, author, or ISBN
  * Iterates through all books in all categories
  * Time Complexity: O(n) where n = total number of books
  * Suitable for small-to-medium libraries
  * Simple to implement and understand

- Category-based Search: First filter by category, then search within
  * Reduces search space for category-specific queries
  * More efficient when user knows the category
  * Maintains the natural library organization

Iterative Logic:
---------------
- All book operations use iterative loops (no recursion needed)
- Examples: add_book(), search_book(), list_books(), remove_book()
- Simple and maintainable for the expected data size
"""

import json
import os
from utils import get_input, print_success, print_error, print_info, log_action

class BookManager:
    def __init__(self):
        self.books_by_category = {}
        self.data_file = 'books.json'
        self.load_data()

    def save_data(self):
        with open(self.data_file, 'w') as f:
            json.dump(self.books_by_category, f, indent=2)

    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                self.books_by_category = json.load(f)
        else:
            self.books_by_category = {}

    def add_book(self):
        title = get_input("Enter Book Title (or type 'back' to return to menu): ")
        if title == 'back': return
        author = get_input("Enter Author: ")
        if author == 'back': return
        isbn = get_input("Enter ISBN: ")
        if isbn == 'back': return
        category = get_input("Enter Category: ")
        if category == 'back': return
        year = get_input("Enter Year: ")
        if year == 'back': return
        publisher = get_input("Enter Publisher: ")
        if publisher == 'back': return
        shelf = get_input("Enter Shelf Location: ")
        if shelf == 'back': return
        book = {
            "title": title,
            "author": author,
            "isbn": isbn,
            "year": year,
            "publisher": publisher,
            "shelf": shelf
        }
        self.books_by_category.setdefault(category, []).append(book)
        self.save_data()
        print_success("Book added!")
        log_action('books.txt', f"Added book: {book}")

    def search_book(self):
        valid_keys = ["title", "author", "isbn"]
        key = get_input("Search by (title/author/isbn, or type 'back' to return to menu): ").lower()
        if key == 'back': return
        if key not in valid_keys:
            print_error(f"Invalid search key. Please choose from: {', '.join(valid_keys)}.\n")
            return
        query = get_input(f"Enter {key}: ")
        if query == 'back': return

        found = False
        for cat, books in self.books_by_category.items():
            for book in books:
                if query.lower() in book.get(key, "").lower():
                    print_info(f"Title: {book['title']}, Author: {book['author']}, ISBN: {book['isbn']}, Category: {cat}, Year: {book['year']}, Publisher: {book['publisher']}, Shelf: {book['shelf']}\n")
                    found = True
        if not found:
            print_error("No book found matching your query.\n")

    def list_books(self):
        print_info("\nAll Books in Library:\n")
        for cat, books in self.books_by_category.items():
            for book in books:
                print(f"Title: {book['title']}, Author: {book['author']}, ISBN: {book['isbn']}, Category: {cat}, Year: {book['year']}, Publisher: {book['publisher']}, Shelf: {book['shelf']}\n")
        if not any(self.books_by_category.values()):
            print_error("No books in the library.\n")

    def remove_book(self):
        isbn = get_input("Enter ISBN of the book to remove (or type 'back' to return to menu): ")
        if isbn == 'back': return
        found = False
        for cat, books in list(self.books_by_category.items()):
            for book in books:
                if book.get('isbn') == isbn:
                    books.remove(book)
                    found = True
                    print_success(f"Book with ISBN {isbn} removed.\n")
                    log_action('books.txt', f"Removed book: {book}")
                    # Remove category if empty
                    if not books:
                        del self.books_by_category[cat]
                    self.save_data()
                    break
            if found:
                break
        if not found:
            print_error(f"No book found with ISBN {isbn}.\n")

    def list_categories(self):
        if not self.books_by_category:
            print_error("No categories found.\n")
            return []
        print_info("\nAvailable Categories:")
        for idx, cat in enumerate(self.books_by_category.keys(), 1):
            print(f"{idx}. {cat}")
        print()
        return list(self.books_by_category.keys())

    def list_books_by_category(self):
        categories = self.list_categories()
        if not categories:
            return
        choice = get_input("Enter category name or number (or type 'back' to return): ")
        if choice == 'back':
            return
        # Allow selection by number or name
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(categories):
                category = categories[idx]
            else:
                print_error("Invalid category number.\n")
                return
        else:
            category = choice
            if category not in categories:
                print_error("Category not found.\n")
                return
        books = self.books_by_category.get(category, [])
        if not books:
            print_error(f"No books found in category '{category}'.\n")
            return
        print_info(f"\nBooks in category '{category}':\n")
        for book in books:
            print(f"Title: {book['title']}, Author: {book['author']}, ISBN: {book['isbn']}, Year: {book['year']}, Publisher: {book['publisher']}, Shelf: {book['shelf']}\n")
        # Optionally allow search/filter within this category
        filter_choice = get_input("Would you like to search/filter within this category? (yes/no): ", allow_back=False).lower()
        if filter_choice in ['yes', 'y']:
            self.search_within_category(category)

    def search_within_category(self, category):
        valid_keys = ["title", "author", "isbn"]
        key = get_input("Search by (title/author/isbn, or type 'back' to return): ").lower()
        if key == 'back': return
        if key not in valid_keys:
            print_error(f"Invalid search key. Please choose from: {', '.join(valid_keys)}.\n")
            return
        query = get_input(f"Enter {key}: ")
        if query == 'back': return
        books = self.books_by_category.get(category, [])
        found = False
        for book in books:
            if query.lower() in book.get(key, "").lower():
                print_info(f"Title: {book['title']}, Author: {book['author']}, ISBN: {book['isbn']}, Year: {book['year']}, Publisher: {book['publisher']}, Shelf: {book['shelf']}\n")
                found = True
        if not found:
            print_error("No book found matching your query in this category.\n")