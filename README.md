# 🏆 Esport Tournament Management System

### PUBG Tournament Management Platform

**BSAI Section 3E | Object-Oriented Programming (OOP) Lab & Theory**

A comprehensive Esports Tournament Management System developed using Python and Object-Oriented Programming principles. The project provides both a command-line interface (CLI) and a modern Streamlit-based web application to manage tournaments, players, teams, organizers, matches, scoring, and leaderboards.

---

## 📌 Project Overview

The Esport Tournament Management System is designed to simplify and organize the management of competitive gaming tournaments.

It provides role-based access for administrators, organizers, and players, allowing each user to perform specific operations according to their responsibilities.

The project combines OOP concepts with a graphical web interface, data management, tournament operations, and automated testing.

## ✨ Key Features

### 🌐 Streamlit Web Application

- Modern and responsive web-based interface.
- Interactive Admin, Organizer, and Player dashboards.
- Dark and Light theme support.
- Tournament statistics and graphical dashboards.
- Team and player management.
- Tournament registration and management.
- Match results and scoring management.
- Player and team leaderboards.
- JSON-based data storage.

### 👨‍💼 Admin Management

- Manage tournament activities.
- Manage player and organizer accounts.
- Create and manage tournaments.
- Approve tournament registrations.
- Monitor teams, matches, and player statistics.
- Access tournament performance information.

### 🎮 Organizer Management

- Manage assigned tournament activities.
- Coordinate teams and tournament matches.
- Enter match results and player statistics.
- Manage tournament-related operations.

### 👤 Player Management

- Player registration and login.
- Player profile management.
- Team joining requests.
- Tournament participation.
- View player statistics and leaderboard rankings.

### 🏅 Tournament Management

- Create and manage tournaments.
- Support multiple teams.
- Manage tournament registrations.
- Schedule matches.
- Record match results.
- Calculate tournament points.
- Track tournament performance and standings.

### 📊 Scoring and Leaderboards

- Placement-based scoring.
- Kill-based scoring.
- Team performance tracking.
- Individual player statistics.
- Tournament standings and rankings.

---

## 🛠️ Technologies Used

| Technology                          | Purpose                           |
| ----------------------------------- | --------------------------------- |
| Python 3.14+                        | Core programming language         |
| Streamlit                           | Web application interface         |
| Pandas                              | Data handling and analysis        |
| JSON                                | Data storage                      |
| Matplotlib / Plotly (if configured) | Data visualization                |
| Unittest                            | Automated testing                 |
| Git & GitHub                        | Version control and collaboration |

---

## 📂 Project Structure

```text
OOP-Lab-Project/
│
├── app.py
│
├── src/
│   ├── main.py
│   ├── player.py
│   ├── team.py
│   ├── user.py
│   ├── registration.py
│   └── pubg_tournament.py
│
├── data/
│   ├── players.json
│   ├── organizers.json
│   └── team_requests.json
│
├── docs/
│   ├── Report.md
│   └── tests.txt
│
├── tests/
│
├── README.md
└── requirements.txt
```

*Note: The structure above represents the main project components. Individual files may vary depending on the current project version.*

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/hunzlashh-glitch/OOP-Lab-Project.git
```

### 2. Navigate to the Project Directory

```bash
cd OOP-Lab-Project
```

### 3. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

If dependencies are not listed in the requirements file, install the web application dependencies manually:

```bash
pip install streamlit pandas
```

---

## 🚀 Running the Application

### Web Application (Streamlit)

Run the following command from the project root:

```bash
python -m streamlit run app.py
```

The application will start locally and open in your default web browser.

If it does not open automatically, visit:

```text
http://localhost:8501
```

### Command-Line Application (CLI)

The original OOP-based console application can be launched using:

```bash
python -m src.main
```

---

## 🧪 Running Automated Tests

Run the automated test suite from the project root:

```bash
python -m unittest discover -v
```

The original console application tests were run using Python 3.14.

---

## 🏆 PUBG Tournament Scoring System

The tournament scoring system uses placement points and kill points to calculate team performance.

### Placement Points

| Position            | Points |
| ------------------- | -----: |
| 1st Place           |     10 |
| 2nd Place           |      6 |
| 3rd Place           |      5 |
| 4th Place           |      4 |
| 5th Place           |      3 |
| 6th Place           |      2 |
| 7th Place           |      1 |
| 8th Place           |      1 |
| 9th Place and Below |      0 |

### Kill Points

Each elimination contributes:

**1 Kill = 1 Point**

### Total Score

```text
Total Team Points = Placement Points + Total Kill Points
```

The leaderboard ranks teams based on their accumulated tournament points.

---

## 🔄 Tournament Workflow

A typical tournament follows this workflow:

1. Admin creates a tournament.
2. Players register and create or join teams.
3. Teams submit tournament registration requests.
4. Admin reviews and approves registrations.
5. Organizers coordinate tournament activities.
6. Matches are scheduled.
7. Match results and player statistics are recorded.
8. Tournament points are calculated.
9. Leaderboards are updated.
10. Final tournament standings are displayed.

---

## 🧠 Object-Oriented Programming Concepts

This project demonstrates important OOP concepts:

- **Encapsulation:** Organizing data and functionality within classes.
- **Inheritance:** Reusing common functionality through class relationships.
- **Polymorphism:** Supporting different behaviors through shared interfaces.
- **Abstraction:** Separating implementation details from user-facing operations.
- **Modularity:** Dividing the application into separate modules.
- **File Handling:** Managing persistent application data using JSON.

---

## 🔐 Data Management and Security

- Application data is organized using JSON files.
- User roles provide access to different application features.
- Account management is handled through the application.
- Avoid committing real user credentials or private information to GitHub.
- Use secure passwords and keep production credentials outside public repositories.
- Back up important tournament data regularly.

---

## 📚 Project Documentation

Additional project documentation is available in the repository:

- [Project Report and Diagrams](docs/Report.md)
- [Automated Test Log](docs/tests.txt)

---

## 👥 Team and Collaboration

This project was developed as part of the **BSAI Section 3E Object-Oriented Programming Lab and Theory** coursework.

The project uses Git and GitHub for version control and collaborative development.

**Repository:**
[https://github.com/hunzlashh-glitch/OOP-Lab-Project](https://github.com/hunzlashh-glitch/OOP-Lab-Project)

**Development Branch:** `Development`

**Main Branch:** `main`

---

## 🎯 Project Objectives

- Apply Object-Oriented Programming concepts in a practical project.
- Develop a functional tournament management system.
- Simplify esports tournament organization.
- Provide role-based access for different users.
- Maintain player, team, and tournament records.
- Demonstrate Python application development.
- Practice collaborative software development using GitHub.

---

## 🔮 Future Enhancements

Potential future improvements include:

- Real-time tournament updates.
- Live match integration.
- PUBG game API integration, where supported.
- Advanced player performance analytics.
- Automated tournament notifications.
- Online database integration.
- Improved authentication and deployment.
- Cloud-based hosting.

---

## 📜 License

This project was developed for educational purposes as part of university coursework.

---

\<p align="center">   \<b>🏆 Esport Tournament Management System\</b>\<br>   Built with Python, Object-Oriented Programming, and Streamlit.   \<br>\<br>   \<i>Organize. Compete. Track. Win.\</i> \</p>
