# Task Nexus API
A relational Task Manager API built with FastAPI, SQLAlchemy, and SQLite — enforcing One-to-Many relationships with Referential Integrity.

## Project Structure
task-nexus-api/
├── main.py          # FastAPI application
├── models.py        # SQLAlchemy models
├── schemas.py       # Pydantic schemas
├── database.py      # Database connection
├── requirements.txt # Dependencies
└── README.md        # Documentation

## Tech Stack
- FastAPI 0.104.1
- SQLAlchemy 2.0.23
- SQLite
- Pydantic 2.5.0
- Python 3.10+

## Database Schema

### Users Table
| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY |
| email | VARCHAR | UNIQUE, NOT NULL |
| username | VARCHAR | UNIQUE, NOT NULL |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP |

### Tasks Table
| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY |
| title | VARCHAR | NOT NULL |
| description | VARCHAR | |
| completed | BOOLEAN | DEFAULT FALSE |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP |
| owner_id | INTEGER | FOREIGN KEY(users.id), NOT NULL |

## Setup Instructions

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn main:app --reload