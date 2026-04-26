# =============================================================================
# Program:     shelf_track.py
# Author:      AD25100019087 (Annelli)
# Version:     1.0
# Date:        2026-03-10
# Description: A bookstore inventory management system that allows staff to
#              add, update, delete, and search book records stored in a local
#              SQLite database. Books and authors are stored in separate,
#              related tables and managed through a text-based menu interface.
# Database:    ebookstore_db.db
# Tables:      book (id, title, authorID, qty)
#              author (id, name, country)
# =============================================================================

import sqlite3
import sys
import time


# ======================================
# HELPER FUNCTIONS
# --------------------------------------
def is_digit(prompt):
    """
    Prompt the user for a non-negative integer, retrying on invalid
    input.

    Args:
        prompt (str): The input prompt to display to the user.

    Returns:
        int: A non-negative integer entered by the user.
    """
    while True:
        try:
            choice = int(input(prompt).strip())
            if choice < 0:
                print("\nPlease enter a positive whole number ...\n")
            else:
                return choice
        except ValueError:
            print("\nPlease enter a positive whole number ...\n")


def is_valid_id(prompt):
    """
    Prompt the user for a exactly 4-digit integer ID, retrying on
    invalid input.

    Args:
        prompt (str): The input prompt to display to the user.

    Returns:
        int: A 4-digit integer entered by the user.
    """
    while True:
        choice = is_digit(prompt)
        if len(str(choice)) == 4:
            return choice
        print("\nID must be exactly 4 digits ...\n")


def is_non_empty(prompt):
    """
    Prompt the user for a non-empty string, retrying if blank input is
    given.

    Args:
        prompt (str): The input prompt to display to the user.

    Returns:
        str: A non-empty, stripped string entered by the user.
    """
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("\nThis field cannot be empty ...\n")


def return_to_menu():
    """
    Print a message and pause briefly before returning to the main
    menu.
    """
    print("\nReturning to the main menu ...")
    time.sleep(1)


# ======================================
# TABLE FUNCTIONS
# --------------------------------------
def create_book_table():
    """
    Create the book table in the database if it does not already exist.

    Exits the program if the table cannot be created.
    """
    try:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS book(
            id INTEGER PRIMARY KEY,
            title VARCHAR(255),
            authorID INTEGER(4),
            qty SMALLINT
            )
        ''')
        db.commit()
    except sqlite3.Error as e:
        print(f"\nFailed to create book table: {e}\n")
        sys.exit(1)


def create_author_table():
    """
    Create the author table in the database if it does not already
    exist.

    Exits the program if the table cannot be created.
    """
    try:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS author(
            id INTEGER PRIMARY KEY,
            name VARCHAR(100),
            country VARCHAR(100)
            )
        ''')
    except sqlite3.Error as e:
        print(f"\nFailed to create author table: {e}\n")
        sys.exit(1)


def populate_book_table(books_in_stock):
    """
    Seed the book table with initial stock data if the table is empty.

    Args:
        books_in_stock (list of tuple): Each tuple contains
            (id, title, authorID, qty) for a book record.

    Exits the program if seeding fails.
    """
    try:
        cursor.execute("SELECT COUNT(*) FROM book")

        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                '''
                INSERT INTO book(id, title, authorID, qty)
                VALUES(?, ?, ?, ?)
                ''',
                books_in_stock,
            )
            db.commit()
    except sqlite3.Error as e:
        print(f"\nFailed to populate book table: {e}\n")
        sys.exit(1)


def populate_author_table(author_info):
    """
    Seed the author table with initial author data if the table is
    empty.

    Args:
        author_info (list of tuple): Each tuple contains
            (id, name, country) for an author record.

    Exits the program if seeding fails.
    """
    try:
        cursor.execute("SELECT COUNT(*) FROM author")

        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                '''
                INSERT INTO author(id, name, country)
                VALUES(?, ?, ?)
                ''',
                author_info,
            )
            db.commit()
    except sqlite3.Error as e:
        print(f"\nFailed to populate author table: {e}\n")
        sys.exit(1)


# ======================================
# MENU FUNCTIONS
# --------------------------------------
def enter_book():
    """
    Prompt the user to add a new book record to the database.

    Checks for duplicate title and author combinations before inserting.
    Qty is capped at 9999.
    """
    try:
        title = is_non_empty("Enter the book title: ")
        author_id = is_valid_id("Enter the author ID: ")

        cursor.execute(
            '''
            SELECT id
            FROM book
            WHERE title = ? AND authorID = ?
            ''',
            (title, author_id)
        )

        if cursor.fetchone() is not None:
            print("\nA book with that title and author already exists.\n")
            return

        author_name = is_non_empty("Enter the author name: ")
        author_country = is_non_empty("Enter the author country: ")

        cursor.execute(
            '''
            SELECT id
            FROM author
            WHERE id = ? AND name = ? AND country = ?
            ''',
            (author_id, author_name, author_country)
        )

        if cursor.fetchone() is None:
            cursor.execute(
                '''
                INSERT INTO author(id, name, country)
                VALUES(?, ?, ?)
                ''',
                (author_id, author_name, author_country)
            )

        while True:
            qty = is_digit("Enter qty in stock: ")
            if qty <= 9999:
                break
            print("\nQty cannot exceed 9999 ...\n")

        cursor.execute(
            '''
            INSERT INTO book(title, authorID, qty)
            VALUES(?, ?, ?)
            ''',
            (title, author_id, qty)
        )
        db.commit()
        print("\nThe book has been captured.\n")
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def update_book():
    """
    Look up a book by ID and display its current details before
    updating.

    Uses an INNER JOIN to retrieve the associated author details.
    Delegates to update_options() for the specific field to update.
    """
    try:
        book_id = is_valid_id("Enter the ID of the book you want to update: ")

        cursor.execute(
            '''
            SELECT book.title, author.name, author.country
            FROM book
            INNER JOIN author ON book.authorID = author.id
            WHERE book.id = ?
            ''',
            (book_id,)
        )
        result = cursor.fetchone()
        if result is None:
            print("\nBook not found.\n")
            return

        print(f"""
    Current details:
    Title: {result[0]}
    Author's Name: {result[1]}
    Author's Country: {result[2]}
    """)

        update_options(book_id)
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def update_options(book_id):
    """
    Present a submenu for choosing which field of a book record to
    update.

    Args:
        book_id (int): The ID of the book to update.
    """
    while True:
        choice = is_digit('''\n
    Choose one of the following options:

    1. Update author
    2. Update title
    3. Update qty
    0. Cancel

    Enter your choice (0-3): ''')

        if choice == 1:
            update_author(book_id)
            return
        elif choice == 2:
            update_title(book_id)
            return
        elif choice == 3:
            update_qty(book_id)
            return
        elif choice == 0:
            print("\nOperation cancelled ...\n")
            time.sleep(1)
            return
        else:
            print("\nInvalid choice. Please try again ...\n")
            time.sleep(1)


def update_author(book_id):
    """
    Update the name and/or country of the author linked to a book.

    Leaving either field blank retains the current value.

    Args:
        book_id (int): The ID of the book whose author will be updated.
    """
    try:
        cursor.execute("SELECT authorID FROM book WHERE id = ?", (book_id,))
        author_id = cursor.fetchone()[0]

        cursor.execute(
            '''
            SELECT name, country
            FROM author
            WHERE id = ?
            ''',
            (author_id,)
        )
        current = cursor.fetchone()

        name = input(
            f"\nEnter new author name "
            f"(current: {current[0]}, leave blank to keep): "
            ).strip()
        country = input(
            f"Enter new author country "
            f"(current: {current[1]}, leave blank to keep): "
            ).strip()

        if not name:
            name = current[0]
        if not country:
            country = current[1]

        cursor.execute(
            "UPDATE author SET name = ?, country = ? WHERE id = ?",
            (name, country, author_id)
        )
        db.commit()
        print("\nThe author details have been updated.\n")
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def update_title(book_id):
    """
    Update the title of a book record.

    Args:
        book_id (int): The ID of the book whose title will be updated.
    """
    try:
        title = is_non_empty("\nEnter the new book title: ")

        cursor.execute(
            '''
            UPDATE book
            SET title = ?
            WHERE id = ?
            ''',
            (title, book_id)
        )
        db.commit()
        print("\nThe title has been updated.\n")
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def update_qty(book_id):
    """
    Update the quantity in stock for a book record.

    Qty is capped at 9999.

    Args:
        book_id (int): The ID of the book whose qty will be updated.
    """
    try:
        while True:
            qty = is_digit("\nEnter new qty in stock: ")
            if qty <= 9999:
                break
            print("\nQty cannot exceed 9999 ...\n")

        cursor.execute("UPDATE book SET qty = ? WHERE id = ?", (qty, book_id))

        db.commit()
        print("\nThe qty has been updated.\n")
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def delete_book():
    """
    Delete a book record from the database by its ID.

    Checks that the book exists before attempting deletion.
    """
    try:
        book_id = is_valid_id("Enter the ID of the book to be deleted: ")

        cursor.execute("SELECT id FROM book WHERE ID = ?", (book_id,))
        if cursor.fetchone() is None:
            print("\nBook not found.\n")
            return

        cursor.execute(
            '''
            DELETE FROM book
            WHERE id = ?
            ''',
            (book_id,)
        )
        db.commit()
        print("\nThe book has been deleted.\n")
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def search_books():
    """Present a submenu for choosing how to search the book records."""
    while True:
        search_by = is_digit(f"""
{"-" * 55}
Would you like to search by:

1. Title
2. Author
3. Book ID
{"-" * 55}

Please choose your option (1-3): """)

        if search_by == 1:
            search_by_title()
            return
        elif search_by == 2:
            search_by_author()
            return
        elif search_by == 3:
            search_by_id()
            return
        else:
            print("Invalid choice. Please try again ...")


def search_by_title():
    """Search for books by title and display all matching records."""
    try:
        title = is_non_empty("Enter the book title: ")

        cursor.execute(
            '''
            SELECT *
            FROM book
            WHERE title = ?
            ORDER BY authorID
            ''',
            (title,)
        )

        results = cursor.fetchall()
        if not results:
            print("\nBook not found.\n")
            return

        print(f"\nRESULTS\n{"-" * 55}")

        for book in results:
            print(f"""
    ID: {book[0]}
    Title: {book[1]}
    AuthorID: {book[2]}
    Qty: {book[3]}
{"-" * 55}
    """)
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def search_by_author():
    """
    Search for all books linked to a given author ID and display the
    results.
    """
    try:
        author_id = is_valid_id("Enter the author ID: ")

        cursor.execute(
            '''
            SELECT *
            FROM book
            WHERE authorID = ?
            ORDER BY title
            ''',
            (author_id,)
        )

        results = cursor.fetchall()
        if not results:
            print("\nNo books found.\n")
            return

        print(f"\nRESULTS\n{"-" * 55}")

        for book in results:
            print(f"""
    ID: {book[0]}
    Title: {book[1]}
    AuthorID: {book[2]}
    Qty: {book[3]}
{"-" * 55}
    """)
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def search_by_id():
    """Search for a single book by its ID and display the record."""
    try:
        book_id = is_valid_id("Enter the book ID: ")

        cursor.execute(
            '''
            SELECT *
            FROM book
            WHERE id = ?
            ''',
            (book_id,)
        )

        book = cursor.fetchone()
        if not book:
            print("\nBook not found.\n")
            return

        print(f"\nDETAILS\n{"-" * 55}")

        print(f"""
    ID: {book[0]}
    Title: {book[1]}
    AuthorID: {book[2]}
    Qty: {book[3]}
{"-" * 55}
    """)
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def view_all():
    """
    Display the title and author details for all books in the database.

    Books and authors are paired positionally using zip(), ordered by
    authorID.
    """
    try:
        cursor.execute("SELECT title FROM book ORDER BY authorID")
        books = cursor.fetchall()

        cursor.execute("SELECT name, country FROM author ORDER BY id")
        authors = cursor.fetchall()

        print(f"\nDetails\n{"-" * 50}")

        for book, author in zip(books, authors):
            print(f"""
    Title: {book[0]}
    Author's Name: {author[0]}
    Author's Country: {author[1]}
    {"-" * 50}""")
    except sqlite3.Error as e:
        print(f"\nDatabase error: {e}\n")


def present_menu():
    """
    Display the main menu and return the user's validated choice.

    Returns:
        int: A menu choice between 0 and 5 inclusive.
    """
    print(f'''
{"=" * 55}
MAIN MENU
{"-" * 55}
1. Enter book
2. Update book
3. Delete book
4. Search books
5. View details of all books
0. Exit
{"-" * 55}
''')

    while True:
        menu_choice = is_digit("Select an option (0-5): ")

        if menu_choice in range(0, 6):
            return menu_choice
        else:
            print("Invalid choice. Please try again ...")


# ======================================
# MAIN PROGRAM
# --------------------------------------
def main():
    """
    Initialise the database connection, set up tables, and run the main
    loop.
    """
    global db, cursor

    books_in_stock = [
        (3001, 'A Tale of Two Cities', 1290, 30),
        (3002, 'Harry Potter and the Philosopher\'s Stone', 8937, 40),
        (3003, 'The Lion, the Witch and the Wardrobe', 2356, 25),
        (3004, 'The Lord of the Rings', 6380, 37),
        (3005, 'Alice\'s Adventures in Wonderland', 5620, 12),
    ]

    author_info = [
        (1290, 'Charles Dickens', 'England'),
        (8937, 'J.K. Rowling', 'England'),
        (2356, 'C.S. Lewis', 'Ireland'),
        (6380, 'J.R.R. Tolkien', 'South Africa'),
        (5620, 'Lewis Carroll', 'England'),
    ]

    with sqlite3.connect("ebookstore_db.db") as db:
        cursor = db.cursor()
        create_book_table()
        populate_book_table(books_in_stock)
        create_author_table()
        populate_author_table(author_info)

        while True:
            menu_choice = present_menu()

            if menu_choice == 1:
                enter_book()
                return_to_menu()
            elif menu_choice == 2:
                update_book()
                return_to_menu()
            elif menu_choice == 3:
                delete_book()
                return_to_menu()
            elif menu_choice == 4:
                search_books()
                return_to_menu()
            elif menu_choice == 5:
                view_all()
                return_to_menu()
            elif menu_choice == 0:
                print(f"{"*" * 23} Goodbye! {"*" * 23}")
                break


if __name__ == "__main__":
    main()
