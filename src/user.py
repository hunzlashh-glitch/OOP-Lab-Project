
from abc import ABC, abstractmethod
import hashlib
import hmac
import secrets


class User(ABC):
    @abstractmethod
    def display_menu(self):
        """Return actions this role can perform."""

    def set_password(self, password):
        if len(password) < 8:
            raise ValueError("Use at least eight characters")
        salt = secrets.token_hex(16)
        self.__password = salt + "." + self._digest(password, salt)

    @staticmethod
    def _digest(password, salt):
        return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600000).hex()

    def login(self, password):
        if not self.__password:
            return False
        salt, digest = self.__password.split(".")
        return hmac.compare_digest(self._digest(password, salt), digest)

    def credential(self):
        return self.__password


    def __init__(self, user_id, name, email, password):

        self.__user_id = user_id
        self.__name = name
        self.__email = email
        self.__password = None
        if password:
            self.set_password(password)

    # Getters

    def get_user_id(self):
        return self.__user_id

    def get_name(self):
        return self.__name

    def get_email(self):
        return self.__email

    # Setters

    def set_name(self, name):
        self.__name = name

    def set_email(self, email):
        self.__email = email

    # Display Method

    def display_info(self):
        print(f"User ID: {self.__user_id}")
        print(f"Name: {self.__name}")
        print(f"Email: {self.__email}")

    def restore_credential(self, digest):
        self.__password = digest
