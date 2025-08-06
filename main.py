"""
Book Lending & Cataloguing System
================================

Data Structures Justification:
-----------------------------
- Books: Stored as a dict of categories mapping to lists of book dicts.
  * Why? Fast category lookup (O(1)), easy grouping, flexible for adding/removing books.
  * Pros: Efficient category-based operations, simple serialization to JSON.
  * Cons: Not ordered within categories, linear search for book details.

- Borrowers: Stored as a dict mapping borrower IDs to borrower info.
  * Why? O(1) lookup by ID, easy to update fines and borrower information.
  * Pros: Fast access, simple updates, efficient for small-to-medium datasets.
  * Cons: Not suitable for range queries or alphabetical listings.

- Lending Queue: Uses deque for in-memory operations, list of dicts in JSON storage.
  * Why? Deque provides efficient append/pop operations for queue behavior.
  * Pros: Fast queue operations, easy serialization/deserialization.
  * Cons: Not ideal for random access or complex queries.

- Overdue Monitoring: Uses min-heap (heapq) for efficient overdue book retrieval.
  * Why? Heap allows O(log n) insertion and O(1) access to soonest due books.
  * Pros: Efficient overdue checking, automatic prioritization by return date.
  * Cons: Requires careful key management, not intuitive for all operations.

Search/Sort Methods:
-------------------
- Linear Search: Used for most lookups (books, borrowers, transactions).
  * Why? Simple to implement, efficient for small-to-medium datasets.
  * Pros: Easy to understand, works well for expected library sizes.
  * Cons: O(n) time complexity, not scalable for very large datasets.

- Sorting: Minimal explicit sorting, but can be added with Python's sorted().
  * Why? Most operations don't require sorted data, but can be added for user convenience.
  * Pros: Easy to implement, improves user experience for listings.
  * Cons: O(n log n) time for large datasets, but acceptable for library use.

Iterative/Recursive Logic:
-------------------------
- All major operations use iterative loops for clarity and maintainability.
- No deep recursion needed due to flat data structure.
- Examples: Listing books, searching borrowers, checking overdues, processing transactions.

Performance Considerations:
--------------------------
- Designed for small-to-medium libraries (up to several thousand books/borrowers).
- Linear search is acceptable for this scale.
- JSON storage provides human-readable data and easy debugging.
- Heap-based overdue checking ensures efficient processing regardless of queue size.
"""

from book_manager import BookManager
from lending_tracker import LendingTracker
from borrower_manager import BorrowerManager
from utils import print_menu, get_input, print_success, print_error, print_info, pause
import traceback

def print_menu_with_remove():
    print("\n" + "="*40)
    print("      Welcome to the Library System")
    print("="*40)
    print("1.  Add Book")
    print("2.  Search Book")
    print("3.  Borrow Book")
    print("4.  Return Book")
    print("5.  List All Books")
    print("6.  List Books by Category")
    print("7.  Show Borrowed Books")
    print("8.  Check Overdues & Update Fines")
    print("9.  Search Borrower by ID")
    print("10. Remove Book")
    print("11. Reports & Data Analysis")
    print("12. Help")
    print("13. Exit")
    print("-"*40)


def show_reports(books, borrowers, lending):
    from utils import print_info, print_error
    import json
    import datetime
    import collections
    print_info("\nReports & Data Analysis:")
    print("1. Most Borrowed Books in the Past Month")
    print("2. Borrowers with Highest Outstanding Fines")
    print("3. Inventory Distribution Across Categories")
    print("4. Back to Main Menu")
    choice = input("Enter report choice: ").strip()
    if choice == "1":
        # Most Borrowed Books in the Past Month
        try:
            with open('transactions.txt', 'r', encoding='utf-8') as f:
                lines = f.readlines()
            now = datetime.datetime.now()
            one_month_ago = now - datetime.timedelta(days=30)
            borrow_counts = collections.Counter()
            for line in lines:
                if line.startswith('Borrowed:'):
                    import re, json
                    match = re.search(r'Borrowed: (\{.*\})', line)
                    if match:
                        tx = json.loads(match.group(1).replace("'", '"'))
                        borrow_date = datetime.datetime.strptime(tx['borrow_date'], "%Y-%m-%d")
                        if borrow_date >= one_month_ago:
                            borrow_counts[tx['isbn']] += 1
            if not borrow_counts:
                print_error("No borrow transactions in the past month.\n")
            else:
                print_info("Most Borrowed Books in the Past Month:")
                for isbn, count in borrow_counts.most_common(5):
                    print(f"ISBN: {isbn}, Times Borrowed: {count}")
        except Exception as e:
            print_error(f"Error reading transactions: {e}\n")
    elif choice == "2":
        # Borrowers with Highest Outstanding Fines (from transactions)
        try:
            with open('transactions.txt', 'r', encoding='utf-8') as f:
                lines = f.readlines()
            fines = collections.defaultdict(int)
            names = {}
            for line in lines:
                if line.startswith('Overdue:'):
                    import re, json
                    match = re.search(r'Overdue: (\{.*\}), Fine: \$(\d+)', line)
                    if match:
                        tx = json.loads(match.group(1).replace("'", '"'))
                        fine = int(match.group(2))
                        fines[tx['borrower_id']] += fine
                        names[tx['borrower_id']] = tx.get('borrower_name', 'Unknown')
            if not fines:
                print_error("No fines found in transaction logs.\n")
            else:
                print_info("Borrowers with Highest Outstanding Fines:")
                for borrower_id, fine in sorted(fines.items(), key=lambda x: x[1], reverse=True)[:5]:
                    print(f"ID: {borrower_id}, Name: {names.get(borrower_id, 'Unknown')}, Fine: ${fine}")
        except Exception as e:
            print_error(f"Error reading transactions: {e}\n")
    elif choice == "3":
        # Inventory Distribution Across Categories
        try:
            with open('books.json', 'r', encoding='utf-8') as f:
                books_data = json.load(f)
            print_info("Inventory Distribution Across Categories:")
            for cat, books_list in books_data.items():
                print(f"Category: {cat}, Number of Books: {len(books_list)}")
        except Exception as e:
            print_error(f"Error reading books: {e}\n")
    else:
        print_info("Returning to main menu.\n")


def main():
    books = BookManager()
    borrowers = BorrowerManager()
    lending = LendingTracker(books, borrowers)

    while True:
        try:
            print_menu_with_remove()
            choice = get_input("Enter choice: ", allow_back=False).lower()

            if choice == "1":
                books.add_book()
                pause()
            elif choice == "2":
                books.search_book()
                pause()
            elif choice == "3":
                lending.borrow_book()
                pause()
            elif choice == "4":
                lending.return_book()
                pause()
            elif choice == "5":
                books.list_books()
                pause()
            elif choice == "6":
                books.list_books_by_category()
                pause()
            elif choice == "7":
                lending.show_borrowed_books()
                pause()
            elif choice == "8":
                lending.check_overdues()
                pause()
            elif choice == "9":
                lending.search_borrower_by_id()
                pause()
            elif choice == "10":
                books.remove_book()
                pause()
            elif choice == "11":
                show_reports(books, borrowers, lending)
                pause()
            elif choice == "12":
                print_info("Help: Use the menu to manage books and lending. Type 'back' at any prompt to return to the main menu.")
                pause()
            elif choice == "13":
                print_info("Exiting system...")
                break
            else:
                print_error("Incorrect choice, try again.")
                pause()
        except Exception as e:
            print_error("An unexpected error occurred. Please try again.")
            with open("error.log", "a") as log:
                log.write(traceback.format_exc() + "\n")

if __name__ == "__main__":
    main()