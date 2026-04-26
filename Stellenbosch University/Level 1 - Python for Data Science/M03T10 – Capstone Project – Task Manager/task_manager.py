"""
===========================================================
 TASK MANAGER – PRACTICAL TASK, PART 3
-----------------------------------------------------------
File:    task_manager.py
Version: 3.1
Date:    14/02/2026
Author:  Annelli

Description:
    A command‑line task management program that allows users
    to register accounts, log in, create tasks, view tasks,
    and delete tasks. Part 3 introduces clearer separation
    of concerns, improved input validation, and refined
    user‑specific task views. Admin‑only functionality is
    expanded to include generating task reports and
    displaying overall statistics for the system.
===========================================================
"""

# ================ Import external modules ================
import sys
import os
import time
from datetime import date, datetime
from tabulate import tabulate
from decimal import Decimal, ROUND_HALF_UP


# =========================================================
# CLASSES
# ---------------------------------------------------------
class User:
    """
    Base class representing a system user.

    Attributes:
        username (str): The user's login name.
        password (str): The user's password.
        user_type (str): "admin" or "std".
    """

    def __init__(self, username):
        self.username = username

    def is_admin(self):
        """
        Return True if the user is an admin.
        """
        return self.username == "admin"

    def display_menu(self):
        """
        Placeholder method overridden by subclasses.
        """
        pass


class AdminUser(User):
    """Represents an admin user with extended permissions."""

    def __init__(self, username):
        super().__init__(username)

    def display_menu(self):
        """
        Display admin menu options.
        """

        print(f"\n{'=' * 55}\n{'MAIN MENU'.center(55)}\n{'=' * 55}")
        print(
            """\nSelect one of the following options:
r   - register a user
a   - add task
va  - view all tasks
vm  - view my tasks
vc  - view completed tasks
del - delete tasks
gr  - generate reports
ds  - display statistics
e   - exit\n"""
        )

        menu = input("Enter your choice: ").strip().lower()
        print("\n")

        return menu


class StandardUser(User):
    """Represents a standard user with limited permissions."""

    def __init__(self, username):
        super().__init__(username)

    def display_menu(self):
        """Display standard user menu options."""

        print(f"\n{'=' * 55}\n{'MAIN MENU'.center(55)}\n{'=' * 55}")
        print(
            """\nSelect one of the following options:
a   - add task
va  - view all tasks
vm  - view my tasks
e   - exit\n"""
        )

        menu = input("Enter your choice: ").strip().lower()
        print("\n")

        return menu


class AppState:
    def __init__(self, users, tasks, current_user, current_user_obj):
        self.users = users
        self.tasks = tasks
        self.current_user = current_user
        self.current_user_obj = current_user_obj


class CancelOperation(Exception):
    """Raised when the user chooses to cancel an operation."""
    pass


class InvalidUser(Exception):
    """Raised when the assignee username is invalid."""
    pass


class InvalidDate(Exception):
    """Raised when the due date is invalid or incorrectly formatted."""
    pass


class TaskDeleteError(Exception):
    """Raised when a task cannot be deleted."""
    pass


class PasswordMismatchError(Exception):
    """Raised when password and confirm passwords do not match."""
    pass


class UsernameTakenError(Exception):
    """
    Raised when a username is not available for registration to prevent
    user duplication.
    """
    pass


# =========================================================
# HELPER FUNCTIONS
# ---------------------------------------------------------

# PERMISSION CHECK
# -------------------------
def require_admin(state):
    """
    Return True if user is admin, otherwise print error and return
    False.
    """
    if not state.current_user_obj.is_admin():
        print_pause("You do not have permission to perform this action.")
        return False
    return True


# INPUT VALIDATION HELPERS
# -------------------------
def get_int(prompt):
    """Confines user input to an integer."""
    while True:
        int_input = input(prompt).strip()
        try:
            return int(int_input)
        except ValueError:
            print_pause(
                "\nInvalid input. Please enter a valid integer.\n"
            )


def prompt_for_date(prompt):
    """
    Repeatedly prompt the user until a valid date is entered.
    Returns:
        datetime object
    """
    while True:
        raw_date = input(prompt).strip()

        try:
            return parse_date(raw_date)
        except ValueError:
            print_pause(
                "\nThe date format is invalid. "
                "Please use DD Mon YYYY.\n"
            )


# DATE HELPERS
# -------------------------
def parse_date(raw_date):
    """
    Parse a raw date string into a datetime object.
    Raises:
        ValueError if the date is invalid or incorrectly formatted.
    """
    return datetime.strptime(raw_date, "%d %b %Y")


def format_date(parsed_date):
    """Formats a date object as 'DD Mon YYYY'."""
    return parsed_date.strftime("%d %b %Y")


def get_current_date():
    """Returns the current date as 'DD Mon YYYY'."""
    return datetime.today().strftime("%d %b %Y")


# PRINT HELPERS
# -------------------------
def print_pause(message):
    """
    Prints the relevant message followed by a short pause
    to improve user experience.
    """
    print(message)
    time.sleep(1)


# USER HELPERS
# -------------------------
def return_users(user_file="user.txt"):
    """Reads user.txt and returns a dictionary of all users."""
    users = {}

    with open(user_file, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                username, password = line.strip().split(", ")
                users[username] = {"password": password}

    return users


def validate_user_exists(users, username):
    """
    Returns True if the username exists in the user dictionary,
    otherwise False.
    """
    return username in users


def commit_users(state, user_file="user.txt"):
    """Takes input from a list of users and writes it to user.txt."""

    with open(user_file, "w", encoding="utf-8") as file:
        for username, details in state.users.items():
            line = f"{username}, {details['password']}\n"
            file.write(line)


def return_current_user_obj(current_user):
    """
    Returns the current user object specifying if the type is
    admin or standard user.
    """

    if current_user == "admin":
        return AdminUser(current_user)
    else:
        return StandardUser(current_user)


def count_users(state):
    """Returns the total amount of users in the database."""
    return len(state.users)


def validate_username_available(users, username):
    """Raise UsernameTakenError if the username already exists."""
    if validate_user_exists(users, username):
        raise UsernameTakenError


def validate_password(password, confirm_pw):
    """Raise PasswordMismatchError if the passwords do not match."""
    if password != confirm_pw:
        raise PasswordMismatchError


# TASK HELPERS
# -------------------------
def ensure_task_file_exists(task_file="tasks.txt"):
    """
    Ensures the task database file exists before the program continues.
     - If the file is missing, the function attempts to create it.
     - If creation succeeds, a confirmation message is shown.
     - If creation fails, and error message is displayed and the program
        exits safely.
    """
    if not os.path.exists(task_file):
        try:
            with open(task_file, "w", encoding="utf-8"):
                pass
            print_pause(
                "The task database could not be located. "
                "A new database has been created."
            )
        except OSError:
            print(
                "The task database could not be located, "
                "and a new one could not be created."
            )
            print(
                "Please check your file permissions or contact "
                "your administrator."
            )
            print_pause("The program will now exit ...")
            sys.exit()


def load_tasks(task_file="tasks.txt"):
    """Loads tasks from tasks.txt and returns a list of tasks."""

    tasks = []

    with open(task_file, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                parts = line.strip().split(", ")
                if len(parts) == 6:
                    tasks.append(parts)
    return tasks


def commit_tasks(state, task_file="tasks.txt"):
    """
    Commits changes to a loaded list of tasks to tasks.txt.
    Returns True if successful, and False if not.
    """

    try:
        with open(task_file, "w", encoding="utf-8") as file:
            for task in state.tasks:
                file.write(", ".join(task) + "\n")
        return True
    except OSError:
        return False


def check_task_active_status(task):
    """Checks whether a task is marked complete or not."""

    status = task[5]
    # --- Check status ---
    if status in ("Yes", "No"):
        return status == "No"
    else:  # Failed to read task status
        return


def print_task(task, index):
    """Prints a single task in a formatted layout."""

    task_header = f"TASK #{index}"

    print(
        f"""{'=' * 55}
{task_header.center(55)}
{'-' * 55}
Task:\t\t\t {task[1]}
Assigned to:\t\t {task[0]}
Date assigned:\t\t {task[3]}
Due date:\t\t {task[4]}
Task complete?\t\t {task[5]}

Task description:

{task[2]}
{'-' * 55}\n"""
    )


def validate_task_number(state, raw_value, cancel_token, allow_completed):
    """
    Validate a raw input string and return a valid task
    number.
    Raises:
        CancelOperation
        ValueError (for invalid input)
    """

    # CANCEL
    if raw_value == str(cancel_token):
        raise CancelOperation()

    # NOT NUMERIC
    if not raw_value.isdigit():
        raise ValueError("not_numeric")

    task_number = int(raw_value)

    # OUT OF RANGE
    if not 1 <= task_number <= len(state.tasks):
        raise ValueError("out_of_range")

    # COMPLETION CHECK
    task = state.tasks[task_number - 1]
    active_status = check_task_active_status(task)

    if active_status is None:
        raise ValueError("status_unreadable")

    if not allow_completed and active_status is False:
        raise ValueError("completed_not_allowed")

    return task_number


def get_valid_task_number(state, cancel_token, allow_completed):
    """UI wrapper around validate_task_number."""

    while True:
        raw = (
            input(f"Select a task number ({cancel_token} to cancel): ")
            .strip()
            .lower()
        )

        try:
            return validate_task_number(
                state,
                raw,
                cancel_token,
                allow_completed,
            )

        except CancelOperation:
            print("\nOperation cancelled.")
            time.sleep(1)
            return cancel_token

        except ValueError as e:
            error = str(e)

            if error == "not_numeric":
                print_pause(
                    "\nInvalid input. Please enter a number.\n"
                )

            elif error == "out_of_range":
                print_pause(
                    "\nInvalid task number. Please try again ...\n"
                )

            elif error == "status_unreadable":
                print_pause(
                    "\nFailed to read task status. Choose another task ...\n"
                )

            elif error == "completed_not_allowed":
                print_pause(
                    "\nTask already marked complete. "
                    "Choose another task ...\n"
                )

            else:
                print_pause("\nUnknown error. Please try again.\n")


def edit_task(state, task, task_number):
    """
    UI wrapper for editing a task's assignee and/or due date.
    Called only after the user selects 'edit task' from view_mine.
    """

    print(
        "\n"
        f"{'=' * 55}\n"
        f"EDIT OPTIONS FOR TASK #{task_number}\n"
        f"{'-' * 55}\n"
        "a  - change assignee\n"
        "d  - change due date\n"
        "b  - change both\n"
        f"{'-' * 55}\n"
    )

    while True:
        choice = input("Enter your choice: ").strip().lower()

        if choice == "a":
            change_assignee(state, task)
            print_pause("\nSaving new assignee ...")
            return

        elif choice == "d":
            change_due_date(state, task)
            print_pause("\nSaving new due date ...")
            return

        elif choice == "b":
            change_assignee(state, task)
            change_due_date(state, task)
            print_pause("\nSaving changes ...")
            return

        print_pause("Invalid option. Please choose a valid edit option.\n")


def validate_and_assign_user(task, new_username, users):
    """
    Validate a new assignee and update the task.
    Raises:
        InvalidUser
    """

    # EMPTY
    if not new_username:
        raise InvalidUser("empty")

    # USER DOES NOT EXIST
    if new_username not in users:
        raise InvalidUser("not_found")

    # VALID — update the task (list index 0)
    task[0] = new_username


def change_assignee(state, task):
    """UI wrapper around validate_and_assign_user."""

    while True:
        new_username = input("Enter the new assignee username: ").strip()

        try:
            validate_and_assign_user(
                task,
                new_username,
                state.users,
            )
            print_pause("\nAssignee updated successfully.\n")
            return

        except InvalidUser as e:
            reason = str(e)

            if reason == "empty":
                print_pause("\nUsername cannot be empty.\n")

            elif reason == "not_found":
                print_pause("\nUser does not exist. Please try again.\n")

            else:
                print_pause("\nInvalid username.\n")


def validate_and_set_due_date(task, raw_date):
    """
    Validate a due date string and update the task.
    Raises:
        InvalidDate
    """

    if not raw_date:
        raise InvalidDate("empty")

    try:
        parsed_date = parse_date(raw_date)
    except ValueError:
        raise InvalidDate("invalid_format")

    formatted = format_date(parsed_date)

    task[4] = formatted


def change_due_date(state, task):
    """UI wrapper around validate_and_set_due_date."""

    while True:
        raw_date = input("\nEnter the new due date (DD Mon YYYY): ").strip()

        try:
            validate_and_set_due_date(task, raw_date)
            print_pause("\nDue date updated successfully.\n")
            return

        except InvalidDate as e:
            reason = str(e)

            if reason == "empty":
                print_pause("\nDue date cannot be empty.\n")

            elif reason == "invalid_format":
                print_pause(
                    "\nThe date format is invalid. Please use DD Mon YYYY "
                    "(e.g., 05 Feb 2024).\n"
                )
            else:
                print_pause("\nInvalid date. Please try again.\n")


def validate_and_mark_complete(task):
    """
    Mark a task as complete.
    """
    task[5] = "Yes"


def mark_task_complete(task):
    """UI wrapper for marking a task as complete."""

    validate_and_mark_complete(task)
    print_pause("\nMarking complete ...\n")


def delete_task_logic(state, task_number):
    """Delete a task by index."""
    state.tasks.pop(task_number - 1)


def calculate_task_stats(state):
    """
    Calculate summary statistics for a list of tasks.

    Each task is a list-like structure where:
        task[4] = due date string in "DD Mon YYYY" format
        task[5] = completion status ("Yes" or "No")

    The function counts total tasks, completed tasks,
    uncompleted tasks, and overdue tasks. Tasks with invalid
    or unparsable due dates are skipped and recorded
    separately. Percentages are calculated only when at least
    one valid task is processed.

    Returns:
        tuple containing:
            count_tasks (int)     - tasks with valid dates
            count_completed (int) - tasks marked completed
            count_uncompleted (int)
            count_overdue (int)   - uncompleted and overdue
            percentage_uncompleted (float)
            percentage_overdue (float)
            skipped_count (int)   - tasks with invalid dates
    """

    count_tasks = 0
    count_completed = 0
    count_uncompleted = 0
    count_overdue = 0
    skipped_count = 0

    for task in state.tasks:
        # --- Verify valid due dates ---
        try:
            due_date_obj = datetime.strptime(task[4], "%d %b %Y").date()
        except ValueError:
            skipped_count += 1  # Invalid date → cannot be overdue
            continue

        # --- Perform calculations ---
        count_tasks += 1

        if task[5] == "Yes":
            count_completed += 1
        elif task[5] == "No":
            count_uncompleted += 1

            if due_date_obj < date.today():
                count_overdue += 1

    # --- Calculate percentages ---
    if count_tasks > 0:
        percentage_uncompleted = (count_uncompleted / count_tasks) * 100
        percentage_overdue = (count_overdue / count_tasks) * 100
    else:
        percentage_uncompleted = 0
        percentage_overdue = 0

    # --- Return results ---
    return (
        count_tasks,
        count_completed,
        count_uncompleted,
        count_overdue,
        Decimal(
            str(percentage_uncompleted)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        ),
        Decimal(str(percentage_overdue)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        ),
        skipped_count,
    )


def calculate_user_stats(state):
    """
    Calculate per‑user task statistics for all users in the system.

    Each task is expected to be a list-like structure where:
        task[0] = username assigned to the task
        task[4] = due date string in the format "DD Mon YYYY"
        task[5] = completion status ("Yes" or "No")

    The function groups tasks by user and calculates, for each user:
        - total number of tasks assigned
        - number of completed tasks
        - number of uncompleted tasks
        - number of overdue tasks (uncompleted and past due date)
        - percentage of all system tasks assigned to that user
        - percentage breakdown of completed, uncompleted,
          and overdue tasks

    Returns:
        user_stats (dict):
            {
                username: {
                    "user_total_tasks": int,
                    "user_tasks_ratio": float,
                    "percentage_completed": float,
                    "percentage_uncompleted": float,
                    "percentage_overdue": float
                },
                ...
            }

        total_users (int):
            Total number of registered users in the system.
    """

    count_tasks = len(state.tasks)  # Total tasks in the system

    # --- Group tasks by username ---
    tasks_by_user = {}
    for task in state.tasks:
        username = task[0]

        if username not in tasks_by_user:
            tasks_by_user[username] = []

        tasks_by_user[username].append(task)

    user_stats = {}

    # --- Calculations ---
    for user, user_tasks in tasks_by_user.items():
        user_total_tasks = len(user_tasks)
        user_completed = sum(1 for task in user_tasks if task[5] == "Yes")
        user_uncompleted = sum(1 for task in user_tasks if task[5] == "No")

        # --- Count overdue tasks ---
        user_overdue = 0
        for task in user_tasks:
            if task[5] == "No":
                try:
                    due_date = datetime.strptime(task[4], "%d %b %Y").date()
                    if due_date < date.today():
                        user_overdue += 1
                except ValueError:
                    pass  # Invalid date → cannot be overdue

        # --- Percentages ---
        percentage_user_tasks = (
            (100 / count_tasks) * user_total_tasks
            if count_tasks else 0
        )
        percentage_user_completed = (
            (100 / user_total_tasks) * user_completed
            if user_total_tasks else 0
        )
        percentage_user_uncompleted = (
            (100 / user_total_tasks) * user_uncompleted
            if user_total_tasks else 0
        )
        percentage_user_overdue = (
            (100 / user_total_tasks) * user_overdue
            if user_total_tasks else 0
        )

        user_stats[user] = {
            "user_total_tasks": user_total_tasks,
            "user_tasks_ratio": Decimal(
                str(percentage_user_tasks)
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            ),
            "percentage_completed": Decimal(
                str(percentage_user_completed)
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            ),
            "percentage_uncompleted": Decimal(
                str(percentage_user_uncompleted)
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            ),
            "percentage_overdue": Decimal(
                str(percentage_user_overdue)
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            ),
        }

    return user_stats


def generate_task_report(state):
    """
    Generate a system‑wide task report based on all stored tasks.

    This function calculates overall task statistics using
    'calculate_task_stats()' and then writes the results to a
    report file via 'write_task_report()'. If no tasks are
    available, a default statistics tuple of zeros is used.

    Tasks with invalid or unparsable due dates are skipped during
    calculation, and a warning is displayed when this occurs.
    Progress messages are printed to provide user feedback while
    the report is being generated.

    Returns:
        None
    """

    # If there are no tasks → substitute stats results with zeros
    if not state.tasks:
        stats = (0, 0, 0, 0, 0, 0, 0)
    else:
        # --- Calculate stats ---
        print("Calculating task stats ...")
        stats = calculate_task_stats(state)
        time.sleep(1)

        skipped_count = stats[6]

        # If tasks with invalid due dates → skip and display message
        if (skipped_count > 0):
            print_pause(
                "Warning: some tasks had invalid dates "
                "and were skipped.\n"
            )

        print_pause("Saving task report ...\n")

    # --- Save report ---
    write_task_report(stats)
    print_pause("Task report ready!\n")


def generate_user_report():
    """
    Generate a report summarising task statistics for each user.

    This function calculates per‑user task statistics using
    'calculate_user_stats()' and then writes the results to a
    report file via 'write_user_report()'. Progress messages are
    displayed to provide feedback while the report is being
    generated.

    The report includes, for each user:
        - total tasks assigned
        - percentage of all system tasks assigned to them
        - percentage completed, uncompleted, and overdue

    Returns:
        total_users (int):
            The total number of registered users in the system.
    """

    # --- Calculate stats ---
    print("Calculating user stats ...")
    user_stats = calculate_user_stats(state)
    time.sleep(1)

    print_pause("Saving user report ...")

    # --- Save report ---
    write_user_report(user_stats)
    print_pause("\nUser report ready!\n")


def write_task_report(stats):
    """
    Write the overall task statistics to the task overview report.

    This function receives a tuple of task statistics (as produced by
    'calculate_task_stats()') and writes them to a file named
    'task_overview.txt'. The values are written as a single
    comma‑separated line in the order they appear in the tuple.

    The report is overwritten each time the function is called.

    Args:
        stats (tuple): A tuple containing system‑wide task statistics.

    Returns:
        None
    """

    with open("task_overview.txt", "w", encoding="utf-8") as file:
        line = ", ".join(str(value) for value in stats)
        file.write(line)


def write_user_report(user_stats):
    """
    Write per‑user task statistics to the user overview report.

    This function receives a dictionary of user statistics (as produced
    by 'calculate_user_stats()') and writes the values to a file named
    'user_overview.txt'. Each line in the file represents one user and
    contains comma‑separated values in the following order:

        username,
        total tasks assigned,
        percentage of all system tasks assigned to that user,
        percentage completed,
        percentage uncompleted,
        percentage overdue

    The report is overwritten each time the function is called.

    Args:
        user_stats (dict): A dictionary containing per‑user task
        statistics.

    Returns:
        None
    """

    with open("user_overview.txt", "w", encoding="utf-8") as file:
        for user, stats in user_stats.items():
            line = (
                f"{user}, "
                f"{stats['user_total_tasks']}, "
                f"{stats['user_tasks_ratio']}, "
                f"{stats['percentage_completed']}, "
                f"{stats['percentage_uncompleted']}, "
                f"{stats['percentage_overdue']}\n"
            )
            file.write(line)


# =========================================================
# MAIN FUNCTIONS
# ---------------------------------------------------------


# REGISTER USER (ADMIN-ONLY FEATURE)
# -------------------------
def reg_user(state):
    """
    Registers a new user by writing their credentials to user.txt
    Only Admin users are allowed to register new users.
    """

    # --- Permission check ---
    if not require_admin(state):
        return

    print(
        f"{'=' * 55}\n"
        f"{'REGISTER USER'.center(55)}\n"
        f"{'=' * 55}\n"
    )

    # --- Collect username ---
    while True:
        # --- Prompt for username ---
        username = input("Choose a username: ").strip()

        try:
            validate_username_available(users, username)
        except UsernameTakenError:
            print_pause("\nUsername taken. Please choose another.\n")
            continue
        else:
            break

    # --- Collect password ---
    while True:
        password = input("Choose a password: ").strip()
        confirm_pw = input("Confirm password: ").strip()

        try:
            validate_password(password, confirm_pw)
        except PasswordMismatchError:
            print_pause("\nPasswords do not match. Try again.\n")
            continue
        else:
            break

    # --- Save user ---
    state.users[username] = {"password": password}

    commit_users(state)
    print_pause("\nNew user was saved successfully!")


# ADD NEW TASK
# -------------------------
def add_task(state):
    """Creates a new task and saves it to tasks.txt."""

    print(
        f"{'=' * 55}\n"
        f"{'ADD NEW TASK'.center(55)}\n"
        f"{'=' * 55}\n"
    )

    # COLLECT TASK DETAILS
    # -------------------------

    # --- Validate username ---
    while True:
        username = input("Enter assignee username: ").strip()

        if validate_user_exists(state.users, username):
            break
        else:
            print_pause("\nUsername does not exist.\n")

    # --- Collect title and description ---
    title = input("Enter task title: ").strip()
    description = input("Enter task description: ").strip()

    # --- Validate due date ---
    parsed_date = prompt_for_date("Enter task due date (e.g. 10 Oct 2019): ")
    due_date = format_date(parsed_date)

    # --- Current date ---
    current_date = get_current_date()

    # --- Default task status ---
    status = "No"

    # Build task record
    task = [
        username,
        title,
        description,
        current_date,
        due_date,
        status,
    ]

    # Mutate state
    state.tasks.append(task)

    # SAVE TASK
    # -------------------------
    tasks_committed = commit_tasks(state)

    if tasks_committed:
        print_pause("\nThe task was saved successfully!")
    elif not tasks_committed:
        print_pause("\nFailed to save task!")


# VIEW ALL TASKS
# -------------------------
def view_all(state):
    """Allows user to view all tasks in the database."""

    print(
        f"{'=' * 55}\n"
        f"{'ALL TASKS'.center(55)}\n"
        f"{'=' * 55}\n"
    )

    # --- Check tasks ---
    if not state.tasks:
        print_pause("There are no tasks to display.")
        return

    # --- Print all tasks ---
    for index, task in enumerate(state.tasks, start=1):
        print_task(task, index)


# VIEW MY TASKS
# -------------------------
def view_mine(state):
    """
    Allow the logged‑in user to view and manage their own tasks.

    This function displays all tasks assigned to the current user and
    provides an interactive menu for selecting and modifying a task.
    Users may mark a task as complete or edit its assignee and/or due
    date. Tasks already marked as complete cannot be edited.

    A recursive helper function is used to validate the task number
    selected by the user, ensuring that:
        - the input is an integer
        - the number is within the valid range
        - the task belongs to the current user
        - the task is not already completed

    Once a valid task is selected, the user is shown a task‑specific
    menu with options to mark the task complete or edit its details.
    Any changes are saved using 'commit_tasks()', and feedback messages
    are displayed throughout the process.

    Args:
        users (list): A list of all registered usernames.
        current_user (str): The username of the logged‑in user.
        tasks (list): A list of all tasks stored in the system.

    Returns:
        None
    """
    while True:
        print(
            f"{'=' * 55}\n"
            f"{'MY TASKS'.center(55)}\n"
            f"{'=' * 55}\n"
        )

        user_has_tasks = False

        # --- Print current user's tasks ---
        for index, task in enumerate(state.tasks, start=1):
            # Task matches current user → print task
            if task[0] == state.current_user:
                user_has_tasks = True
                print_task(task, index)

        if not user_has_tasks:
            print_pause("You have no tasks assigned.")
            return

        # --- Select a task ---
        task_number = get_valid_task_number(
            state, cancel_token=-1, allow_completed=False
        )

        if task_number == -1:
            break

        # Valid selection
        task = state.tasks[task_number - 1]
        print_pause(f"\nTask #{task_number} has been selected.\n")

        # --- Task menu ---
        print(
            "\n"
            f"{'=' * 55}\n"
            f"{'TASK OPTIONS'.center(55)}\n"
            f"{'-' * 55}\n"
            "e  - edit task\n"
            "mc - mark complete\n"
            f"{'-' * 55}\n"
        )

        while True:
            task_option = input("Enter your choice: ").strip().lower()

            if task_option not in ("e", "mc"):
                print_pause("\nInvalid choice. Please try again.\n")
                continue

            # Mark complete
            if task_option == "mc":
                mark_task_complete(task)
                break

            # Edit task
            if task_option == "e":
                edit_task(state, task, task_number)
                break

        # --- Save changes ---
        tasks_committed = commit_tasks(state)

        if tasks_committed:
            print_pause("\nChanges saved successfully!")

            print(
                "\n*** You can now choose another task or exit to the "
                "main menu. ***\n"
            )
            time.sleep(3)
            continue

        elif not tasks_committed:
            print_pause("\nFailed to save changes.")
            return


# VIEW COMPLETED TASKS (ADMIN-ONLY FEATURE)
# -------------------------
def view_completed(state):
    """Allows the Admin user to view completed tasks."""

    # --- Permission check ---
    if not state.current_user_obj.is_admin():
        print_pause(
            "You do not have permission to perform this action."
        )
        return

    print(
        f"{'=' * 55}\n"
        f"{'COMPLETED TASKS'.center(55)}\n"
        f"{'=' * 55}\n")

    found_completed_task = False

    # --- Print completed tasks ---
    for index, task in enumerate(state.tasks, start=1):
        if task[5] == "Yes":
            found_completed_task = True
            print_task(task, index)

    if not found_completed_task:
        print_pause("There are no completed tasks.")
        return


# DELETE TASKS (ADMIN-ONLY FEATURE)
# -------------------------
def delete_task(state):
    """
    Allows Admin to delete a task by selecting it from a numbered
    list.
    """
    # --- Permission check ---
    if not require_admin(state):
        return

    # --- Check for tasks ---
    if not state.tasks:
        print_pause("\nThere are no tasks to delete.")
        return

    # --- Print tasks ---
    print(
        f"{'=' * 55}\n"
        f"{'DELETE TASKS'.center(55)}\n"
        f"{'=' * 55}\n"
    )

    for index, task in enumerate(state.tasks, start=1):
        print_task(task, index)

    # --- Select task to delete ---
    task_number = get_valid_task_number(
        state,
        cancel_token="c",
        allow_completed=True
    )

    if task_number == "c":
        return

    # --- Safety confirmation ---
    while True:
        confirm = input(
            f"\nAre you sure you want to delete Task #{task_number}? (y/n): "
        ).strip().lower()

        if confirm == "n":
            print_pause("\nDelete cancelled.")
            return

        elif confirm == "y":
            break

        else:
            print_pause("\nInvalid choice. Please try again.")

    # --- Perform deletion ---
    try:
        delete_task_logic(state, task_number)
    except TaskDeleteError:
        print_pause(f"\nCould not delete Task #{task_number}!")
        return

    # --- Commit changes ---
    tasks_committed = commit_tasks(state)

    if tasks_committed:
        print_pause(f"\nTask #{task_number} successfully deleted.")
    else:
        print_pause(f"\nCould not delete Task #{task_number}!")


# GENERATE REPORTS (ADMIN-ONLY FEATURE)
# -------------------------
def generate_reports(state):
    """
    This function generates all reports. Reports can later be
    displayed by selecting the 'display statistics' menu option.

    Includes:
        - Task overview report, using 'generate_task_report()'
        - User overview report, using 'generate_user_report()'

    Feedback messages are displayed throughout the process.
    """

    # --- Permission check ---
    if not require_admin(state):
        return

    # --- Generate reports ---
    print_pause("Generating all reports ...\n")

    generate_task_report(state)
    generate_user_report()

    print_pause("All reports have been generated.")


# DISPLAY STATISTICS (ADMIN-ONLY FEATURE)
# -------------------------
def display_stats(state):
    """
    This function displays task overview and user overview statistics
    previously generated by selecting the 'generate reports' menu
    function. If the user did not select to generate reports,
    'generate_reports()' will be called to generate the necessary
    reports.

    Report data is retrieved from task_overview.txt and
    user_overview.txt and are shown in tabulated format for improved
    readability.
    """

    # --- Permission check ---
    if not require_admin(state):
        return

    # --- Verify reports exist ---
    if not os.path.exists("task_overview.txt") or not os.path.exists(
        "user_overview.txt"
    ):
        print_pause(
            "Warning: Some reports are missing. "
            "All reports will now be generated.\n"
        )
        generate_reports(state)

    # --- Print statistics ---
    total_users = count_users(state)

    print(
        f"{'=' * 55}\n"
        "TASK STATISTICS\n"
        f"{'-' * 55}\n"
    )

    with open("task_overview.txt", "r", encoding="utf-8") as file:
        line = file.readline().strip()
        values = line.split(", ")

        headers = [
            "Total Tasks",
            "Completed",
            "Uncompleted",
            "Overdue",
            "% Uncompleted",
            "% Overdue",
            "Tasks Skipped",
        ]

        print(tabulate([values], headers=headers, tablefmt="grid"))

    print(
        "\n"
        f"{'=' * 55}\n"
        "USER STATISTICS\n"
        f"{'-' * 55}\n"
    )

    print(f"{'-' * 55}")
    print(f"Number of users registered: {total_users}")
    print(f"{'-' * 55}")

    rows = []

    with open("user_overview.txt", "r", encoding="utf-8") as file:
        for line in file:
            values = line.strip().split(", ")
            rows.append(values)

        headers = [
            "User",
            "User's Total Tasks",
            "% Assigned to User",
            "% Completed",
            "% Uncompleted",
            "% Overdue",
        ]

        print(tabulate(rows, headers=headers, tablefmt="grid"))


# =========================================================
# MAIN PROGRAM
# =========================================================

# ============================
# LOGIN SECTION
# ----------------------------
# Handles user login by loading credentials from user.txt and
# validating username and password input through a loop.

# --- Load users ---
users = return_users()

print(
    f"{'=' * 55}\n"
    f"{'USER LOGIN'.center(55)}\n"
    f"{'-' * 55}"
)

# --- User login ---
while True:
    username = input("\nPlease enter your username: ").strip()

    # Validate username
    user_exists = validate_user_exists(users, username)

    if user_exists:
        # Validate password
        while True:
            password = input("Please enter your password: ")

            if password == users[username]["password"]:
                current_user = username

                print_pause("\nYou have logged in successfully!")
                break
            else:
                print_pause("\nIncorrect password.\n")

        # Login successful → exit login sequence
        break

    else:  # No such user found → retry username
        print_pause("\nNo such user found. Please try again ...")


# --- Create the correct user object ---
current_user_obj = return_current_user_obj(current_user)

# --- Load tasks ---
ensure_task_file_exists()
tasks = load_tasks()

state = AppState(users, tasks, current_user, current_user_obj)

while True:
    # ============================
    # MAIN MENU
    # ----------------------------

    # --- Display menu ---
    menu = current_user_obj.display_menu()

    # --- REGISTER USER (ADMIN-ONLY FEATURE) ---
    if menu == "r":
        reg_user(state)

        print_pause("\nReturning to main menu ...")
        continue

    # --- ADD NEW TASK ---
    elif menu == "a":
        add_task(state)

        print_pause("\nReturning to main menu ...")
        continue

    # --- VIEW ALL TASKS ---
    elif menu == "va":
        view_all(state)

        print_pause("\nReturning to main menu ...")
        continue

    # --- VIEW MY TASKS ---
    elif menu == "vm":
        view_mine(state)

        print_pause("\nReturning to main menu ...")
        continue

    # --- VIEW COMPLETED TASKS (ADMIN-ONLY FEATURE) ---
    elif menu == "vc":
        view_completed(state)

        print_pause("\nReturning to main menu ...")
        continue

    # --- DELETE TASKS (ADMIN-ONLY FEATURE) ---
    elif menu == "del":
        delete_task(state)

        print_pause("\nReturning to main menu ...")
        continue

    # --- GENERATE REPORTS (ADMIN-ONLY FEATURE) ---
    elif menu == "gr":
        generate_reports(state)

        print_pause("\nReturning to main menu ...")
        continue

    # --- DISPLAY STATISTICS (ADMIN-ONLY FEATURE) ---
    elif menu == "ds":
        display_stats(state)

        print_pause("\nReturning to main menu ...")
        continue

    # --- EXIT TASK MANAGER ---
    elif menu == "e":
        greeting = f"{'*' * 22} Goodbye!!! {'*' * 22}"
        print_pause(f"{greeting.center(56)}")
        sys.exit()

    # Invalid choice → retry menu input
    else:
        print_pause("\nInvalid menu choice. Please try again.")

# ====================== END OF CODE ======================
