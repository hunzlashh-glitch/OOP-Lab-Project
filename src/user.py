
class User:

    def __init__(self, user_id, name, email, password):

        self.__user_id = user_id
        self.__name = name
        self.__email = email
        self.__password = password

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
