
if __package__:
    from .user import User
else:
    from user import User


class Organizer(User):

    def display_menu(self):
        return "create schedule assign enroll team roster delete".split()

    def __init__(self, user_id, name, email, password, organization_name):

        super().__init__(user_id, name, email, password)

        self.__organization_name = organization_name

    def get_organization_name(self):
        return self.__organization_name

    def display_info(self):

        super().display_info()

        print(f"Organization: {self.__organization_name}")

    def create_tournament(self):
        print("Organizer is creating a tournament.")
