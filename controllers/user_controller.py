"""User controller: retrieval and persistence helpers.

This module provides a thin controller layer around the `SQL` abstraction used
by the app. It focuses on fetching users from the database and returning
`User` objects. Note: the mapping from a DB row to the `User` constructor is
application-specific — see the comments in `get_by_id`.
"""

from models.user import User
from sql import SQL
from typing import Optional


class UserController:
    """Controller handling user-related database operations.

    The controller is initialized with an `SQL` instance (a small database
    wrapper provided by `sql.py`). Methods should translate DB rows into
    domain objects (`User`).
    """

    def __init__(self, db: SQL):
        # Store the provided database abstraction for reuse in methods.
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Return a `User` for `user_id`, or `None` when not found.
        Args:
            user_id (int): the unique identifier of the user to fetch.
        Returns:
            Optional[User]: the corresponding `User` object, or `None` if not found
        """
        rows = self.db.execute("SELECT * FROM users WHERE id = ?", user_id)
        # print(rows)
        if not rows:
            return None
        
        # Select the first row from the results
        row = rows[0]

        user = User(row['username'], row['password_hash'])
        user.id = row['id']

        return user
    
    def get_by_username(self, username: str) -> Optional[User]:
        """Return a `User` for `username`, or `None` when not found.
        Args:
            username (str): the username of the user to fetch.
        Returns:
            Optional[User]: the corresponding `User` object, or `None` if not found
        """
        rows = self.db.execute("SELECT * FROM users WHERE username = ?", username)
        if not rows:
            return None
        
        # Select the first row from the results
        row = rows[0]

        user = User(row['username'], row['password_hash'], row['private_account'])
        user.id = row['id']

        return user
    
    def create_user(self, user: User) -> int:
        """Insert a new user into the database.
        Args:
            user (User): the `User` object to insert.
        Returns:
            int: the newly created user's ID.
        """
        user_id = self.db.execute(
            "INSERT INTO users (username, password_hash, private_account) VALUES (?, ?, ?)",
            user.login,
            user.password_hash,
            user.private_account
        )
        return user_id
    
    def get_all_users(self) -> list[User]:
        """Return all users in the database.
        
        Returns:
            list[User]: list of all users
        """
        rows = self.db.execute("SELECT * FROM users")
        users = []
        for row in rows:
            user = User(row['username'], row['password_hash'], row['private_account'])
            user.id = row['id']
            users.append(user)
        return users
    
    def update_private_account(self, user_id: int, private_account: bool) -> None:
        """Update the private_account status of a user.
        Args:
            user_id (int): the ID of the user to update.
            private_account (bool): the new private_account status.
        """
        self.db.execute(
            "UPDATE users SET private_account = ? WHERE id = ?",
            int(private_account),
            user_id
        )

    def delete(self, user_id: int) -> None:
        """Delete a user from the database.
        Args:
            user_id (int): the ID of the user to delete.
        """
        self.db.execute(
            "DELETE FROM users WHERE id = ?",
            user_id
        )