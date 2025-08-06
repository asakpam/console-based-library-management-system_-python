"""
Lending Tracker Module
=====================

Data Structures:
---------------
- Queue: Uses collections.deque for in-memory lending transactions
  * Why deque? Efficient append/pop operations for queue behavior
  * Pros: Fast O(1) append and pop operations
  * Cons: Not ideal for random access or complex queries

- Priority Queue (Min-Heap): Uses heapq for overdue book monitoring
  * Why heap? Efficient O(log n) insertion and O(1) access to minimum element
  * Perfect for overdue checking: always get the soonest due book first
  * Automatic prioritization by return date

- JSON Storage: List of transaction dictionaries for persistence
  * Simple serialization/deserialization
  * Human-readable format for debugging
  * Easy to backup and restore

Search Methods:
--------------
- Linear Search: Used for finding transactions by borrower ID or ISBN
  * Iterates through all transactions in the queue
  * Time Complexity: O(n) where n = number of transactions
  * Suitable for typical library transaction volumes

- Priority-based Search: Heap-based retrieval for overdue books
  * Automatically sorts by return date
  * Efficient for processing overdue books in chronological order
  * O(log n) insertion, O(1) retrieval of next due book

Iterative Logic:
---------------
- All transaction processing uses iterative loops
- Overdue checking: Iterate through heap, process each overdue book
- Transaction search: Iterate through queue, match criteria
- No recursion needed due to flat transaction structure

Performance Considerations:
--------------------------
- Heap ensures efficient overdue processing regardless of queue size
- Linear search acceptable for typical transaction volumes
- JSON storage provides easy debugging and data portability
"""

import json
import os
from collections import deque
from datetime import datetime, timedelta
from utils import get_input, print_success, print_error, print_info, log_action
import heapq

class LendingTracker:
    def __init__(self, books, borrowers):
        self.queue = deque()
        self.books = books
        self.borrowers = borrowers
        self.data_file = 'lending.json'
        self.load_data()

    def save_data(self):
        with open(self.data_file, 'w') as f:
            json.dump(list(self.queue), f, indent=2)

    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                data = json.load(f)
                self.queue = deque(data)
            print(f"[DEBUG] Loaded {len(self.queue)} transactions from {self.data_file}.")
        else:
            self.queue = deque()
            print(f"[DEBUG] No {self.data_file} found. Starting with empty queue.")

    def borrow_book(self):
        # Prompt for all borrower details
        name = get_input("Enter Borrower Name: ")
        if name == 'back': return
        borrower_id = get_input("Enter Borrower ID: ")
        if borrower_id == 'back': return
        contact = get_input("Enter Borrower Contact Info: ")
        if contact == 'back': return
        isbn = get_input("Enter Book ISBN: ")
        if isbn == 'back': return
        borrow_date = datetime.today()
        return_date = borrow_date + timedelta(days=14)
        # Check if book exists
        book_exists = False
        for books in self.books.books_by_category.values():
            for book in books:
                if book.get("isbn") == isbn:
                    book_exists = True
                    break
            if book_exists:
                break
        if not book_exists:
            print_error(f"Book with ISBN {isbn} does not exist.")
            return
        transaction = {
            "isbn": isbn,
            "borrower_id": borrower_id,
            "borrower_name": name,
            "borrower_contact": contact,
            "borrow_date": borrow_date.strftime("%Y-%m-%d"),
            "return_date": return_date.strftime("%Y-%m-%d"),
            "status": "borrowed"
        }
        # Append to queue and save
        self.queue.append(transaction)
        self.save_data()
        print_success("Book borrowed successfully!")
        log_action('transactions.txt', f"Borrowed: {transaction}")

    def return_book(self):
        borrower_id = get_input("Enter Borrower ID (or type 'back' to return to menu): ")
        if borrower_id == 'back': return
        isbn = get_input("Enter Book ISBN: ")
        if isbn == 'back': return
        for i, transaction in enumerate(self.queue):
            if transaction["borrower_id"] == borrower_id and transaction["isbn"] == isbn and transaction["status"] == "borrowed":
                transaction["status"] = "returned"
                print_success(f"Book {isbn} returned by {transaction['borrower_name']}")
                self.queue.remove(transaction)
                self.save_data()
                log_action('transactions.txt', f"Returned: {transaction}")
                return
        print_error("No matching borrowed book found for this borrower and ISBN.")

    def show_borrowed_books(self):
        found = False
        print(f"[DEBUG] Checking {len(self.queue)} transactions for borrowed books...")
        for transaction in self.queue:
            if transaction.get("status") == "borrowed":
                isbn = transaction.get('isbn', 'N/A')
                borrower_name = transaction.get('borrower_name', 'N/A')
                borrower_id = transaction.get('borrower_id', transaction.get('borrower', 'N/A'))
                contact = transaction.get('borrower_contact', 'N/A')
                borrow_date = transaction.get('borrow_date', 'N/A')
                return_date = transaction.get('return_date', 'N/A')
                print_info(f"ISBN: {isbn}, Borrower: {borrower_name} (ID: {borrower_id}), Contact: {contact}, Borrow Date: {borrow_date}, Return Date: {return_date}")
                found = True
            elif 'status' not in transaction:
                print_error("[Warning] Malformed or legacy transaction found and skipped.")
        if not found:
            print_error("No books are currently borrowed.")

    def check_overdues(self):
        heap = []
        print_info(f"Checking {len(self.queue)} transactions for overdues...")
        overdue_list = []
        for transaction in self.queue:
            if transaction.get("status") == "borrowed":
                return_date = transaction.get("return_date")
                # Defensive: skip if return_date is not a string
                if not isinstance(return_date, str) or not return_date.strip():
                    print_info(f"Skipping transaction with missing or empty return date.")
                    continue
                # Use id(transaction) to avoid TypeError if dates are equal
                heapq.heappush(heap, (return_date, id(transaction), transaction))
        overdue_found = False
        today = datetime.today()
        while heap:
            return_date_str, _, transaction = heapq.heappop(heap)

            if not return_date_str or not isinstance(return_date_str, str) or return_date_str.strip() == "":
                print_info(f"Skipping transaction with missing or empty return date.")
                continue

            try:
                return_date = datetime.strptime(return_date_str, "%Y-%m-%d")
            except Exception as e:
                print_info(f"Skipping transaction with invalid return date: {return_date_str}")
                continue

            days_overdue = (today - return_date).days

            if days_overdue > 0:
                last_check_str = transaction.get("last_fine_check_date")
                last_check_date = None
                if last_check_str:
                    try:
                        last_check_date = datetime.strptime(last_check_str, "%Y-%m-%d")
                    except ValueError:
                        pass

                if last_check_date and last_check_date.date() >= today.date():
                    continue

                overdue_found = True
                transaction["status"] = "overdue"

                new_fine = days_overdue
                if last_check_date:
                    days_since_last_check = (today - last_check_date).days
                    new_fine = days_since_last_check
                
                if new_fine > 0:
                    borrower_id = transaction.get('borrower_id')
                    borrower_name = transaction.get('borrower_name', 'Unknown')

                    if not borrower_id:
                        print_info(f"Skipping transaction with missing borrower ID.")
                        continue

                    if borrower_id in self.borrowers.borrowers:
                        self.borrowers.borrowers[borrower_id]["fines"] += new_fine
                        self.borrowers.save_data()

                    print_error(f"Book ISBN {transaction.get('isbn', 'N/A')} is overdue. A new fine of ${new_fine} has been added to borrower {borrower_id} ({borrower_name}). Total days overdue: {days_overdue}.")
                    log_action('transactions.txt', f"Overdue: {transaction}, Fine: ${new_fine}")

                    overdue_list.append({
                        'isbn': transaction.get('isbn', 'N/A'),
                        'borrower_id': borrower_id,
                        'borrower_name': borrower_name,
                        'days_overdue': days_overdue,
                        'fine': new_fine
                    })
                
                transaction["last_fine_check_date"] = today.strftime("%Y-%m-%d")
        if not overdue_found:
            print_success("No overdue books found.")
        else:
            print_info("\nSummary of Overdue Books and Fines:")
            print("{:<15} {:<15} {:<20} {:<15} {:<10}".format('ISBN', 'Borrower ID', 'Borrower Name', 'Days Overdue', 'Fine'))
            print("-"*75)
            for item in overdue_list:
                print("{:<15} {:<15} {:<20} {:<15} ${:<10}".format(
                    item['isbn'], item['borrower_id'], item['borrower_name'], item['days_overdue'], item['fine']))
        self.save_data()
        pause()

    def search_borrower_by_id(self):
        borrower_id = get_input("Enter Borrower ID to search: ")
        found = False
        print(f"[DEBUG] Searching {len(self.queue)} transactions for borrower ID '{borrower_id}'...")
        for transaction in self.queue:
            t_borrower_id = transaction.get("borrower_id", transaction.get("borrower"))
            if t_borrower_id == borrower_id:
                print_info(f"Status: {transaction.get('status','').capitalize()}, ISBN: {transaction.get('isbn','N/A')}, Name: {transaction.get('borrower_name','N/A')}, Contact: {transaction.get('borrower_contact','N/A')}, Borrow Date: {transaction.get('borrow_date','N/A')}, Return Date: {transaction.get('return_date','N/A')}")
                found = True
            elif 'borrower_id' not in transaction and 'borrower' not in transaction:
                print_error("[Warning] Malformed or legacy transaction found and skipped.")
        if not found:
            print_error("No transactions found for this borrower ID.")