
if __package__:
    from .user import User
else:
    from user import User


class Admin(User):

    def display_menu(self):
        return "accounts review approve create schedule assign enroll team roster delete".split()

    def __init__(self, user_id, name, email, password, admin_level):

        super().__init__(user_id, name, email, password)

        self.__admin_level = admin_level

    def get_admin_level(self):
        return self.__admin_level

    def display_info(self):

        super().display_info()

        print(f"Admin Level: {self.__admin_level}")

    def manage_tournament(self):
        print("Admin is managing tournaments.")
