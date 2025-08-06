"""
Borrower Manager Module
======================

Data Structure: Dictionary Mapping Borrower ID -> Borrower Information
---------------------------------------------------------------------
- Structure: {borrower_id: {name, contact, fines, borrowed_books}}
- Why this structure?
  * O(1) lookup by borrower ID (most common access pattern)
  * Easy to update borrower information and fines
  * Simple to serialize to JSON for persistence
  * Efficient for small-to-medium borrower databases

Search Methods:
--------------
- Exact Match Search: Direct dictionary lookup by borrower ID
  * Time Complexity: O(1) - fastest possible lookup
  * Used for: checking if borrower exists, updating fines, retrieving info

- Partial Match Search: Iterate through all borrowers for substring matching
  * Time Complexity: O(n) where n = number of borrowers
  * Used for: finding borrowers when ID is partially known
  * Flexible but slower than exact match

- Linear Search: Used for listing all borrowers
  * Iterates through all borrowers in the dictionary
  * Simple and straightforward for small datasets

Iterative Logic:
---------------
- All borrower operations use iterative loops
- Examples: list_borrowers(), recursive_search_by_id()
- No recursion needed due to flat data structure
- Simple and maintainable for expected borrower volumes

Performance Considerations:
--------------------------
- Dictionary provides optimal performance for ID-based lookups
- Linear search acceptable for typical library borrower counts
- JSON storage enables easy data backup and restoration
"""

import json
import os
from utils import get_input, print_success, print_error, print_info, log_action

class BorrowerManager:
    def __init__(self):
        self.borrowers = {}
        self.data_file = 'borrowers.json'
        self.load_data()

    def save_data(self):
        with open(self.data_file, 'w') as f:
            json.dump(self.borrowers, f, indent=2)

    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                self.borrowers = json.load(f)
        else:
            self.borrowers = {}

    def add_borrower(self):
        name = get_input("Enter Name (or type 'back' to return to menu): ")
        if name == 'back': return
        id_number = get_input("Enter ID Number: ")
        if id_number == 'back': return
        contact = get_input("Enter Contact Info: ")
        if contact == 'back': return
        self.borrowers[id_number] = {
            "name": name,
            "borrowed": [],
            "fines": 0,
            "contact": contact
        }
        self.save_data()
        print_success("Borrower registered.")
        log_action('borrowers.txt', f"Registered borrower: ID={id_number}, Name={name}, Contact={contact}")

    def is_registered(self, id_number):
        return id_number in self.borrowers

    def list_borrowers(self):
        print_info("\nAll Registered Borrowers:")
        for id_number, info in self.borrowers.items():
            print(f"ID: {id_number}, Name: {info['name']}, Contact: {info['contact']}, Fines: {info['fines']}")
        if not self.borrowers:
            print_error("No borrowers registered.")

    def recursive_search_by_id(self):
        from utils import get_input, print_info, print_error
        if not self.borrowers:
            print_error("No borrowers registered.\n")
            return
        search_id = get_input("Enter Borrower ID to search (or type 'back' to return): ")
        if search_id == 'back':
            return
        match_type = get_input("Search type - exact or partial? (exact/partial): ", allow_back=False).lower()
        found = False
        if match_type == 'exact':
            borrower = self.borrowers.get(search_id)
            if borrower:
                print_info(f"\nID: {search_id}, Name: {borrower['name']}, Contact: {borrower['contact']}, Fines: {borrower['fines']}, Borrowed: {borrower['borrowed']}\n")
                found = True
        elif match_type == 'partial':
            for id_number, info in self.borrowers.items():
                if search_id in id_number:
                    print_info(f"\nID: {id_number}, Name: {info['name']}, Contact: {info['contact']}, Fines: {info['fines']}, Borrowed: {info['borrowed']}\n")
                    found = True
        else:
            print_error("Invalid search type. Please enter 'exact' or 'partial'.\n")
            return
        if not found:
            print_error("No borrower found matching the given ID.\n")