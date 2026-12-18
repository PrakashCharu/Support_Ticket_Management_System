# Online Support Ticket Management System

## About the Project

As part of my FastAPI practical assignment, I developed an **Online Support Ticket Management System** to manage customer support requests through REST APIs.

The main idea behind this project is to provide a simple system where users can register, log in, raise support tickets, and track their progress. An administrator has additional permissions to manage users and oversee all support tickets.

I built the application using FastAPI and SQLite, with SQLAlchemy for database operations and Pydantic for request validation and response formatting. I also implemented session-based authentication, role-based access control, application logging, in-memory caching, and automated testing.

The application follows a REST API approach, and I have used FastAPI's Swagger UI to interact with and test the available endpoints.

## Project Objectives

The main objectives of this project are:

- To develop REST APIs for managing support tickets.
- To implement user registration and secure login using password hashing.
- To maintain user sessions without using JWT authentication.
- To provide separate permissions for normal users and administrators.
- To ensure that users can access and manage only their own tickets.
- To provide dashboards with useful ticket statistics.
- To maintain application logs for important operations and errors.
- To implement in-memory caching to reduce repeated database queries.
- To test API functionality, validation, authorization, and exception handling using Pytest and MagicMock.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | REST API development |
| SQLite | Database |
| SQLAlchemy | Database models and ORM operations |
| Pydantic | Request validation and response schemas |
| Starlette SessionMiddleware | Session-based authentication |
| pwdlib with Argon2 | Password hashing and verification |
| Pytest | Automated testing |
| MagicMock | Mocking database operations during testing |
| Python Logging | Application activity and error logging |
| Swagger UI | API documentation and testing |

## Application Features

### 1. User Registration and Authentication

Users can create an account by providing their name, email address, and password.

- Email addresses must be unique.
- Passwords are hashed before being stored in the database.
- Public registration always creates a normal user account.
- Users can log in using their registered email and password.
- Inactive accounts cannot log in.
- Users can log out, which clears their active session.

I used session-based authentication with Starlette's `SessionMiddleware` instead of JWT authentication, as required by the assignment.

### 2. Role-Based Access Control

The application supports two roles:

**Normal User**

- Access their own dashboard.
- Create new support tickets.
- View their submitted tickets.
- Update and delete their own tickets.
- Cannot access administrator endpoints.
- Cannot view or modify another user's tickets.

**Administrator**

- Access the administrator dashboard.
- View all registered users.
- View all support tickets along with their associated user information.
- Update or delete any support ticket.
- Change ticket status and priority.

An administrator account is created separately through the initial setup script rather than through public registration.

### 3. Support Ticket Management

Users can create support tickets by providing:

- Title
- Description
- Category
- Priority

The available ticket categories are:

- Technical
- Billing
- General

The available priority levels are Low, Medium, and High.

Each ticket is automatically associated with the currently logged-in user. The application does not accept a user ID from the client when creating a ticket.

Tickets support the following statuses:

- Open
- In Progress
- Resolved
- Closed

The application supports complete updates through PUT requests and partial updates through PATCH requests.

### 4. User Dashboard

The user dashboard provides an overview of the logged-in user's support activity.

It displays:

- Welcome message with the user's name and ID.
- Total number of submitted tickets.
- Number of open tickets.
- Number of tickets in progress.
- Number of resolved tickets.
- Recently submitted tickets.

The dashboard displays only the current user's information.

### 5. Administrator Dashboard

The administrator dashboard provides an overall view of the application.

It displays:

- Total registered users.
- Total support tickets.
- Open tickets.
- Tickets in progress.
- Resolved tickets.
- Closed tickets.

The administrator can also access the complete user list and ticket list through separate endpoints.

### 6. Application Logging

I implemented Python's logging module to record important application activities.

The application records:

- Successful registration and login.
- Failed login attempts.
- Successful logout.
- Ticket creation, viewing, updating, and deletion.
- Administrator activities.
- Authorization failures.
- Validation errors.
- Database and unexpected exceptions.

Logs are stored in:

`logs/application.log`

The logging configuration uses a rotating file handler to prevent the log file from growing indefinitely. Passwords, password hashes, and secret keys are not included in the logs.

### 7. In-Memory Caching

I implemented a basic in-memory caching mechanism using a Python dictionary.

The ticket listing endpoint uses caching to avoid repeatedly fetching the same user's ticket records from the database.

- Each user has a separate cache key.
- Cached data has a time-to-live of five minutes.
- A cache hit returns the stored result without querying the database again.
- Cache entries are invalidated when tickets are created, updated, or deleted.
- Administrator ticket updates also invalidate the affected user's cache.

This keeps cached ticket data separate between users and helps reduce unnecessary database operations.

## Database Design

I used SQLite as the database and SQLAlchemy to define and manage the database models.

The application contains exactly two database tables, as required by the assignment.

### Users Table

Stores the details of registered users and administrators.

| Field | Description |
|---|---|
| id | Primary key |
| name | User's full name |
| email | Unique email address |
| password | Hashed password |
| role | User role (user/admin) |
| is_active | Account activation status |
| created_at | Account creation timestamp |

### Support Tickets Table

Stores the support tickets submitted by users.

| Field | Description |
|---|---|
| id | Primary key |
| title | Ticket title |
| description | Detailed issue description |
| category | Technical, Billing, or General |
| priority | Low, Medium, or High |
| status | Current ticket status |
| created_at | Ticket creation timestamp |
| updated_at | Last update timestamp |
| user_id | Foreign key referencing users.id |

### Relationship

The database follows a one-to-many relationship:

- One user can create multiple support tickets.
- Each support ticket belongs to exactly one user.
- The `user_id` field in the support tickets table references the `id` field in the users table.

## API Endpoints

The following endpoints are implemented in the application.

### General Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome message |
| GET | `/health` | Health check |

### Authentication Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/login` | Log in and create a session |
| POST | `/logout` | Log out and clear the session |

### Ticket Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tickets` | Create a new ticket |
| GET | `/tickets` | Get the logged-in user's tickets |
| GET | `/tickets/{ticket_id}` | Get a specific ticket |
| PUT | `/tickets/{ticket_id}` | Completely update a ticket |
| PATCH | `/tickets/{ticket_id}` | Partially update a ticket |
| DELETE | `/tickets/{ticket_id}` | Delete a ticket |

### User Dashboard

| Method | Endpoint | Description |
|---|---|---|
| GET | `/dashboard` | Get the logged-in user's dashboard |

### Administrator Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/admin/dashboard` | Get overall application statistics |
| GET | `/admin/users` | View all registered users |
| GET | `/admin/tickets` | View all support tickets |
| PATCH | `/admin/tickets/{ticket_id}` | Update ticket status or priority |

All protected endpoints require a valid login session. Administrator endpoints are restricted to users with the administrator role.

## HTTP Status Codes and Error Handling

The application uses appropriate HTTP status codes to communicate the result of API requests.

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Resource created successfully |
| 204 | Resource deleted successfully |
| 401 | User is not authenticated |
| 403 | User does not have the required permission |
| 404 | Requested resource not found |
| 409 | Conflict, such as an already registered email |
| 422 | Request validation failed |
| 500 | Internal server error |

For security, unexpected internal errors are logged on the server, while clients receive a safe error response without internal implementation details.

## Project Structure

The project is organized into separate Python modules to keep the application easier to understand and maintain.

```text
SupportTicketManagement/
│
├── main.py
├── database.py
├── models.py
├── schemas.py
├── auth.py
├── crud.py
├── cache.py
├── logging_config.py
├── create_admin.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_tickets.py
│   ├── test_admin.py
│   ├── test_mocking.py
│   └── test_schemas.py
│
├── screenshots/Swagger_Screenshots
│   ├── Positive/
│   │   ├── P01_Register.png
│   │   ├── ...(upto P17)
│   │
│   ├── Negative/
│   │   ├── N01_InvalidEmailRegistration.png
│   │   ├── ...(upto P18)
│   │
│   └── Exceptions/
│       ├── E01_TicketCreationFailure.png
│       ├── E02_TicketRetrievalFailure.png
│       ├── E03_TicketUpdateFailure.png
│       ├── E04_TicketDeletionFailure.png
│       ├── E06_DatabaseDependencyFailure.png
│       
├── screenshots/Pytest_results
│   ├── Final_all_tests_passed
│   ├── successful pytest passed
|
|
├── logs/
│   └── application.log
|
├── Support_Ticket_Scenario_Verification_Template.xlsx
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── support_tickets.db
└── README.md
```

**Description of important files:**

- `main.py` – Contains the FastAPI application, API routes, middleware, and exception handlers.
- `database.py` – Handles the database connection and SQLAlchemy session.
- `models.py` – Defines the User and SupportTicket database models.
- `schemas.py` – Defines Pydantic schemas for validation and API responses.
- `auth.py` – Handles password hashing, login verification, and authentication dependencies.
- `crud.py` – Contains database operations for support tickets.
- `cache.py` – Implements the in-memory ticket caching mechanism.
- `logging_config.py` – Configures application logging.
- `create_admin.py` – Creates an administrator account through the initial setup process.
- `tests/` – Contains automated tests for authentication, ticket operations, administrator functionality, schemas, and mocking.

The database file and actual `.env` file are generated locally and should not be committed to the repository.

## Installation and Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone <https://github.com/PrakashCharu/Support_Ticket_Management_System>
cd SupportTicketManagement
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Add the following configuration:

```env
SECRET_KEY=your-own-secret-key
DATABASE_URL=sqlite:///./support_tickets.db
```

Use a strong, randomly generated secret key for your local environment. Do not share or commit the actual `.env` file.

### 5. Create the Administrator Account

Run the following command:

```bash
python create_admin.py
```

Follow the prompts to enter the administrator's name, email, and password.

This creates the administrator account separately from the public registration process.

### 6. Start the Application

Run the FastAPI application using Uvicorn:

```bash
uvicorn main:app --reload
```

The application will be available at:

`http://127.0.0.1:8000`

## API Documentation and Testing

FastAPI automatically generates interactive API documentation.

Once the application is running, open:

**Swagger UI:** `http://127.0.0.1:8000/docs`

**ReDoc:** `http://127.0.0.1:8000/redoc`

I used Swagger UI to send API requests, check responses, and verify the functionality of the endpoints.

For protected endpoints, log in first so that the session cookie can be used for subsequent requests.

## Automated Testing

I used Pytest and FastAPI's TestClient to test the application.

The tests cover:

- User registration and duplicate email validation.
- Successful and unsuccessful login.
- Session creation and logout.
- Access to protected endpoints.
- Ticket creation and retrieval.
- Ticket updates using PUT and PATCH.
- Ticket deletion.
- Ticket ownership and access restrictions.
- Administrator permissions.
- Dashboard responses.
- Invalid input and validation errors.
- Mocked database operations using `unittest.mock.MagicMock`.
- Exception handling and error responses.

The tests use an isolated in-memory SQLite database so that test execution does not interfere with the application's actual database.

To run the complete test suite:

```bash
pytest -v
```

## Security and Access Control

Security and data access restrictions were important parts of this implementation.

I incorporated the following measures:

- Passwords are stored as secure hashes rather than plain text.
- Session-based authentication is used instead of JWT.
- Public registration cannot create administrator accounts.
- Protected endpoints verify the logged-in user's session.
- Role-based dependencies restrict administrator operations.
- Users cannot access or modify tickets belonging to other users.
- User IDs for newly created tickets are obtained from the authenticated session.
- Password hashes are excluded from user API responses.
- Sensitive information is not written to application logs.
- Internal exception details are not exposed in API responses.

## Limitations and Future Improvements

The current implementation focuses on the requirements of the practical assignment. There are some areas that could be improved in a future version:

- The application currently uses SQLite and could be migrated to a larger database if required.
- The in-memory cache is temporary and is cleared when the application restarts.
- The application currently provides REST APIs and Swagger documentation rather than a separate graphical frontend.
- Features such as email notifications, file attachments, and ticket comments could be added later.
- Additional deployment and production security configurations would be needed before using the application in a real-world environment.

## Conclusion

Through this project, I gained practical experience in developing REST APIs using FastAPI and working with SQLAlchemy, Pydantic, SQLite, and session-based authentication.

I also learned how to implement role-based access control, manage relationships between database tables, handle API validation and exceptions, maintain application logs, and improve performance through caching.

Working on the testing part helped me understand how to verify API behavior using Pytest, TestClient, and MagicMock.

Overall, this project helped me understand how the different components of a backend application work together to build a structured and secure API-based system.