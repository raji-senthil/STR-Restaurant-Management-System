# STR Restaurant Management System

A web-based restaurant management system built with Python Flask and SQLite. It has a customer module for ordering food and an admin module for managing orders and viewing sales reports.

## Features

### Customer
- Registration and login
- Food menu
- Shopping cart
- Online food ordering
- Order tracking
- Table reservation

### Admin
- View customer details
- Manage food orders
- Weekly food sales report

## Tech Stack
- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **Database:** SQLite

## Project Structure
```text
STR-Restaurant-Management-System/
  app.py             # Flask application and routes
  models.py          # Database models
  seed.py            # Loads initial data
  requirements.txt   # Python dependencies
  templates/         # HTML pages
  static/            # CSS, JavaScript and images
```

## How to Run Locally

1. Clone the repository:

   ```
   git clone https://github.com/raji-senthil/STR-Restaurant-Management-System.git
   cd STR-Restaurant-Management-System
   ```

2. Create and activate a virtual environment (Windows):

   ```
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

4. Load the initial data:

   ```
   python seed.py
   ```

5. Start the application:

   ```
   python app.py
   ```

6. Open http://127.0.0.1:5000 in your browser.

## Author

**Rajeshwari S**, MCA student at Madurai Kamaraj University

- Portfolio: https://raji-senthil.github.io
- LinkedIn: https://www.linkedin.com/in/rajeshwari-s-7a97a6454
- GitHub: https://github.com/raji-senthil
