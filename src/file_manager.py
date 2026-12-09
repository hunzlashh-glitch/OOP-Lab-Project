
import json
import os


class FileManager:

    def __init__(self):

        self.__data_folder = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data"
        )

    def save_data(self, file_name, data):

        file_path = os.path.join(self.__data_folder, file_name)

        with open(file_path, "w") as file:
            json.dump(data, file, indent=4)

        print(f"{file_name} saved successfully!")

    def load_data(self, file_name):

        file_path = os.path.join(self.__data_folder, file_name)

        with open(file_path, "r") as file:
            return json.load(file)
