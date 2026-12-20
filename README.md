\# PennyTrack – Expense Tracker



PennyTrack is a simple web-based expense tracking application built using Python, Flask, and SQLite. It helps users record, manage, filter, and export their daily expenses.



\## Features



\- Add new expenses.

\- View all recorded expenses.

\- Edit existing expenses.

\- Delete expenses.

\- Filter expenses by category.

\- Filter expenses by date range.

\- View total expenses.

\- Export expense records as a CSV file.

\- Responsive interface for different screen sizes.

\- SQLite database for storing expense records.



\## Technologies Used



\- Python

\- Flask

\- SQLite

\- HTML

\- CSS

\- CSV



\## Project Structure



```text

ExpenseTracker/

│

├── app.py

├── requirements.txt

├── README.md

├── .gitignore

├── Procfile

│

├── templates/

│   ├── base.html

│   ├── index.html

│   └── edit.html

│

├── static/

│   └── style.css

│

└── tests/

&#x20;   ├── \_\_init\_\_.py

&#x20;   └── test\_app.py

```



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd ExpenseTracker

```



\### 2. Create a virtual environment



```bash

python -m venv .venv

```



\### 3. Activate the virtual environment



Windows PowerShell:



```powershell

.venv\\Scripts\\Activate.ps1

```



\### 4. Install dependencies



```bash

pip install -r requirements.txt

```



\### 5. Run the application



```bash

python app.py

```



Open your browser and visit:



```text

http://127.0.0.1:5000

```



\## Running Tests



Run the automated tests using:



```bash

python -m unittest discover -s tests -v

```



\## Health Check



Visit:



```text

http://127.0.0.1:5000/health

```



The endpoint returns the application health status.



\## Database



PennyTrack uses SQLite to store expense records. The database is created automatically when the application starts.



\## Future Improvements



\- User authentication.

\- Monthly expense reports.

\- Data visualization and charts.

\- Budget management.

\- Improved reporting features.



\## Author



Developed as part of the Python Internship Capstone Project.

