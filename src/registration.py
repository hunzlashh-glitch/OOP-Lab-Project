
class Registration:

    def __init__(self, registration_id, team, tournament):

        self.__registration_id = registration_id
        self.__team = team
        self.__tournament = tournament
        self.__status = "Pending"

    def get_registration_id(self):
        return self.__registration_id

    def get_status(self):
        return self.__status

    def register_team(self):

        if self.__status == "Pending":

            success = self.__tournament.add_team(self.__team)

            if success:

                self.__status = "Approved"
                print("Registration successful!")

            else:

                self.__status = "Rejected"
                print("Registration rejected!!!")

        else:

            print("Team registration already processed!!!")
            
    def display_registration(self):

        print(f"Registration ID: {self.__registration_id}")
        print(f"Team: {self.__team.get_team_name()}")
        print(f"Tournament: {self.__tournament.get_name()}")
        print(f"Status: {self.__status}")
