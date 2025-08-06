"""
Utility Functions Module
=======================

Purpose: Provides common functionality used across the library system
-------------------------------------------------------------------
- Input validation and sanitization
- Colored console output for better user experience
- Menu display and screen management
- Logging functionality for audit trails

Data Structures Used:
--------------------
- String manipulation for input processing
- Colorama library for cross-platform colored output
- File I/O for logging transactions and actions

Search/Processing Methods:
-------------------------
- Input validation: Linear processing of user input strings
- String matching: Simple substring and exact match operations
- File operations: Sequential reading/writing for logging

Iterative Logic:
---------------
- Input validation loops: Continue until valid input is received
- Menu display: Iterate through menu options for display
- Logging: Sequential file operations for audit trails

Performance Considerations:
--------------------------
- Simple string operations are O(n) where n = input length
- File I/O operations are minimal and don't impact performance
- Colorama initialization is one-time overhead
"""

import colorama
from colorama import Fore, Style
import os
import sys

colorama.init(autoreset=True)

def clear_screen():
    if sys.platform.startswith('win'):
        os.system('cls')
    else:
        os.system('clear')

def pause():
    input(Fore.YELLOW + '\nPress Enter to continue...')

def print_success(msg):
    print(Fore.GREEN + msg)

def print_error(msg):
    print(Fore.RED + msg)

def print_info(msg):
    print(Fore.CYAN + msg)

def print_menu():
    clear_screen()
    print(Style.BRIGHT + "\n" + "="*40)
    print("      Welcome to the Library System")
    print("="*40)
    print("1.  Add Book")
    print("2.  Search Book")
    print("3.  Register Borrower")
    print("4.  Borrow Book")
    print("5.  Return Book")
    print("6.  List All Books")
    print("7.  List All Borrowers")
    print("8.  Show Borrowed Books")
    print("9.  Help")
    print("10. Exit")
    print("-"*40)

def get_input(prompt, allow_back=True, validator=None):
    while True:
        value = input(Fore.YELLOW + prompt)
        if allow_back and value.strip().lower() == 'back':
            return 'back'
        if validator and not validator(value):
            print_error("Invalid input. Please try again.")
            continue
        if value.strip() == '':
            print_error("Input cannot be empty. Please try again.")
            continue
        return value.strip()

def log_action(filename, message):
    with open(filename, 'a', encoding='utf-8') as f:
        f.write(message + '\n') 