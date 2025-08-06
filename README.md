# Book Lending & Cataloguing System

### Description
This is an offline, console-based system for managing book inventory, borrowers, lending, and overdue tracking at Ebenezer Community Library.

### Features
- Add/search/sort books
- Register borrowers
- Borrow/return books (queue-based)
- Track overdue items
- Store data using Python structures and file I/O

### Technical Documentation

#### Data Structures Justification

**Books Management:**
- **Structure:** Dictionary of categories mapping to lists of book dictionaries
- **Why?** Fast category lookup (O(1)), natural library organization, easy grouping
- **Pros:** Efficient category-based operations, simple JSON serialization
- **Cons:** Not ordered within categories, linear search for book details

**Borrower Management:**
- **Structure:** Dictionary mapping borrower IDs to borrower information
- **Why?** O(1) lookup by ID, easy to update fines and borrower information
- **Pros:** Fast access, simple updates, efficient for small-to-medium datasets
- **Cons:** Not suitable for range queries or alphabetical listings

**Lending Queue:**
- **Structure:** Deque for in-memory operations, list of dicts in JSON storage
- **Why?** Deque provides efficient append/pop operations for queue behavior
- **Pros:** Fast queue operations, easy serialization/deserialization
- **Cons:** Not ideal for random access or complex queries

**Overdue Monitoring:**
- **Structure:** Min-heap (heapq) for efficient overdue book retrieval
- **Why?** Heap allows O(log n) insertion and O(1) access to soonest due books
- **Pros:** Efficient overdue checking, automatic prioritization by return date
- **Cons:** Requires careful key management, not intuitive for all operations

#### Search and Sort Methods

**Linear Search:**
- Used for most lookups (books, borrowers, transactions)
- **Why?** Simple to implement, efficient for small-to-medium datasets
- **Pros:** Easy to understand, works well for expected library sizes
- **Cons:** O(n) time complexity, not scalable for very large datasets

**Priority-based Search:**
- Heap-based retrieval for overdue books
- **Why?** Automatically sorts by return date, efficient processing
- **Pros:** O(log n) insertion, O(1) retrieval of next due book
- **Cons:** More complex than linear search

**Sorting:**
- Minimal explicit sorting, but can be added with Python's sorted()
- **Why?** Most operations don't require sorted data, but can be added for user convenience
- **Pros:** Easy to implement, improves user experience for listings
- **Cons:** O(n log n) time for large datasets, but acceptable for library use

#### Iterative vs Recursive Logic

**All major operations use iterative loops:**
- Listing books, searching borrowers, checking overdues, processing transactions
- **Why?** Clarity and maintainability, no deep recursion needed due to flat data structure
- **Examples:** 
  - `list_books()`: Iterate through all categories and books
  - `search_book()`: Linear search through all books
  - `check_overdues()`: Iterate through heap, process each overdue book

#### Performance Considerations

- **Designed for:** Small-to-medium libraries (up to several thousand books/borrowers)
- **Linear search:** Acceptable for this scale
- **JSON storage:** Provides human-readable data and easy debugging
- **Heap-based overdue checking:** Ensures efficient processing regardless of queue size

### How to Run
1. Make sure Python 3 is installed.
2. Install dependencies:
```bash
pip install colorama
```
3. Open a terminal or command prompt.
4. Navigate to the folder containing these files.
5. Run the program:
```bash
python main.py
```

### Project Files
- `main.py`: Entry point with comprehensive documentation
- `book_manager.py`: Manages books with category-based organization
- `borrower_manager.py`: Handles borrower registration and fine tracking
- `lending_tracker.py`: Manages lending/return queue with priority-based overdue monitoring
- `utils.py`: Utility functions for colored output and input validation
- `books.json`: Book data organized by categories
- `borrowers.json`: Borrower data with fine tracking
- `lending.json`: Current lending transactions
- `transactions.txt`: Audit log of all lending activities
- `error.log`: Error tracking for debugging

### Algorithm Complexity Summary
- **Book Lookup:** O(n) linear search
- **Borrower Lookup:** O(1) dictionary access
- **Category Access:** O(1) dictionary access
- **Overdue Checking:** O(log n) heap operations
- **Transaction Processing:** O(n) linear search
- **Data Storage:** O(1) JSON serialization/deserialization