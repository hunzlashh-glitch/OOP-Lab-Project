
if __package__:
    from .user import User
else:
    from user import User


class Player(User):

    def display_menu(self):
        return "team roster join enroll".split()

    def __init__(self, user_id, name, email, password, game_name, game_id):

        super().__init__(user_id, name, email, password)

        self.__game_name = game_name
        self.__game_id = game_id

    def get_game_name(self):
        return self.__game_name

    def get_game_id(self):
        return self.__game_id

    def display_info(self):

        super().display_info()

        print(f"Game Name: {self.__game_name}")
        print(f"Game ID: {self.__game_id}")
