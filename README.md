Coffee Shop API — User Management Module

A modular, production-ready FastAPI service for managing user authentication, authorization, and verification within the Coffee Shop system.


Features
User Registration — new users can sign up using email and password.
JWT Authentication — secure access/refresh token system.
Email Verification — after signup, users must confirm their email.
Automatic Cleanup — unverified users older than 2 days are deleted automatically (via Celery task).
Role System — admin and regular user roles with access control.


API Endpoints
Authentication & Verification
POST /auth/login      → Obtain JWT tokens  
POST /auth/refresh    → Refresh access token  
POST /auth/verify     → Confirm email verification


User Management
GET /users/me         → Get current user profile  
POST /users/signup    → Register a new user  

Admin Managment
GET /admin/users            → List all users  
GET /admin/users/{id}       → Get user by ID
PATCH /admin/users/{id}     → Update user info (partial)  
DELETE /admin/users/{id}    → Delete user


Tech Stack
FastAPI — high-performance Python web framework
SQLAlchemy — ORM for database interaction
PostgreSQL — main database
Redis + Celery — background task processing
Docker & Docker Compose — containerized setup


Setup & Run
1. Clone the repository

2. Configure environment variables
Create a .env file based on .env.example.

3. Run with Docker
docker compose up --build
API will be available at: http://localhost:8001


JWT Keys
This service uses JWT for authentication and requires private and public keys.
You need to generate them manually before starting the application.
Generate the keys:

openssl genrsa -out secrets/jwt_private.pem 2048
openssl rsa -in secrets/jwt_private.pem -pubout -out secrets/jwt_public.pem

These files are ignored by .gitignore and should not be committed to the repository.
The secrets folder itself remains in the project structure.


Example Verification Task
A Celery task sends a verification email after registration.
Another periodic task removes unverified users after 48 hours.


Code Style & Formatting
This project follows strict code formatting conventions to maintain readability and consistency.
isort .
black .


Create Admin User
After containers are up, you can manually create an admin user inside the backend container:
docker compose exec backend python manage.py 


Documentation
Swagger UI: http://localhost:8001/docs


Notes
Some features (like actual email sending) are simulated for demonstration.
In production, use real email/SMS providers and secure environment variables.


