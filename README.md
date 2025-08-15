# Quiz Management System

A comprehensive web-based quiz management system built with Vue.js frontend and Flask backend, featuring real-time quiz taking, automated reporting, and administrative controls.

## 🚀 Project Overview

This is a full-stack quiz management application that allows:

- **Students** to take quizzes, view their performance, and download personal reports
- **Administrators** to manage subjects, chapters, quizzes, and students while generating comprehensive analytics
- **Real-time** quiz taking with timer functionality and performance tracking
- **Automated** report generation using Celery background tasks
- **Data visualization** through interactive charts and dashboards

## 🏗️ Architecture

### Backend (Flask + SQLAlchemy + Celery)

- **Framework**: Flask 3.1.1 with SQLAlchemy ORM
- **Database**: SQLite with JSON support for flexible question options
- **Task Queue**: Celery with Redis broker for background job processing
- **Authentication**: JWT-based token system with role-based access control
- **API**: RESTful endpoints with CORS support

### Frontend (Vue.js 3 + Vite)

- **Framework**: Vue.js 3 with Composition API
- **Build Tool**: Vite for fast development and building
- **Routing**: Vue Router for SPA navigation
- **Charts**: Chart.js for data visualization
- **Styling**: Bootstrap 5 for responsive design
- **Notifications**: Vue Toastification for user feedback

## 📁 Project Structure

```
MAD-2 Project/
├── backend/                 # Flask backend application
│   ├── app.py              # Main Flask application entry point
│   ├── models.py           # Database models and relationships
│   ├── routes.py           # API endpoints and business logic
│   ├── tasks.py            # Celery background tasks
│   ├── config.py           # Configuration management
│   ├── celery_config.py    # Celery configuration
│   ├── mail.py             # Email functionality
│   ├── requirements.txt    # Python dependencies
│   ├── steps.txt           # Setup instructions
│   └── reports/            # Generated CSV reports storage
├── frontend/               # Vue.js frontend application
│   ├── src/
│   │   ├── components/     # Reusable Vue components
│   │   ├── views/          # Page-level components
│   │   ├── charts/         # Chart visualization components
│   │   ├── router/         # Vue Router configuration
│   │   ├── App.vue         # Root component
│   │   └── main.js         # Application entry point
│   ├── package.json        # Node.js dependencies
│   └── vite.config.js      # Vite configuration
└── README.md               # This file
```

## 🗄️ Database Schema

### Core Models

#### User Management

- **User**: Student accounts with authentication and profile information
- **Admin**: Administrative accounts with elevated privileges

#### Content Structure

- **Subject**: Top-level categories (e.g., Mathematics, Science)
- **Chapter**: Subdivisions within subjects
- **Quiz**: Assessments tied to specific chapters
- **Question**: Individual quiz questions with multiple choice options

#### Assessment & Analytics

- **UserAnswer**: Student responses with timing and correctness tracking
- **Scores**: Quiz performance metrics and timestamps

### Key Relationships

- Subjects contain multiple Chapters
- Chapters contain multiple Quizzes and Questions
- Users take Quizzes and generate UserAnswers
- Performance is tracked through Scores
- All relationships maintain referential integrity

## 🔧 Features

### Student Features

- **User Registration & Authentication**: Secure account creation and login
- **Quiz Dashboard**: View available quizzes by subject and chapter
- **Real-time Quiz Taking**: Interactive quiz interface with timer
- **Performance Tracking**: View scores and attempt history
- **Personal Reports**: Download CSV reports of individual performance
- **Responsive Design**: Mobile-friendly interface

### Admin Features

- **Student Management**: Add, edit, and manage student accounts
- **Content Management**: Create and organize subjects, chapters, and quizzes
- **Quiz Creation**: Build quizzes with multiple choice questions
- **Analytics Dashboard**: Visual charts showing performance metrics
- **Comprehensive Reporting**: Generate and download detailed CSV reports
- **System Monitoring**: Track quiz attempts and user engagement

### Technical Features

- **JWT Authentication**: Secure token-based authentication
- **Role-based Access Control**: Different permissions for students and admins
- **Background Task Processing**: Automated report generation using Celery
- **Real-time Updates**: Live quiz timer and progress tracking
- **Data Export**: CSV report generation for analysis
- **Error Handling**: Comprehensive error handling with user feedback

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Node.js 16+
- Redis server
- Git

### Backend Setup

1. **Navigate to backend directory**

   ```bash
   cd backend
   ```

2. **Create virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the backend directory with:

   ```
   SECRET_KEY=your_secret_key_here
   DATABASE_URL=sqlite:///quiz_app.db
   MAIL_SERVER=smtp.gmail.com
   MAIL_PORT=587
   MAIL_USE_TLS=True
   MAIL_USERNAME=your_email@gmail.com
   MAIL_PASSWORD=your_app_password
   ```

5. **Initialize database**
   ```bash
   python
   >>> from app import app
   >>> from models import db
   >>> with app.app_context():
   ...     db.create_all()
   >>> exit()
   ```

### Frontend Setup

1. **Navigate to frontend directory**

   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

### Running the Application

1. **Start Redis server** (in a new terminal)

   ```bash
   cd backend
   redis-server
   ```

2. **Start Celery worker** (in a new terminal)

   ```bash
   cd backend
   celery -A tasks.celery_app worker --loglevel=info
   ```

3. **Start Celery beat scheduler** (in a new terminal)

   ```bash
   cd backend
   celery -A tasks.celery_app beat --loglevel=info
   ```

4. **Start Flask backend** (in a new terminal)

   ```bash
   cd backend
   flask run
   ```

5. **Start Vue.js frontend** (in a new terminal)
   ```bash
   cd frontend
   npm run dev
   ```

### Access Points

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:5000
- **Redis**: localhost:6379

## 📊 API Endpoints

### Authentication

- `POST /login` - Student login
- `POST /admin-login` - Admin login
- `POST /register` - Student registration
- `POST /logout` - User logout

### Quiz Management

- `GET /quiz/<quiz_id>` - Get quiz details and questions
- `POST /submit-quiz` - Submit quiz answers
- `GET /quiz-list` - Get available quizzes
- `POST /create-quiz` - Create new quiz (admin only)
- `POST /create-question` - Add questions to quiz (admin only)

### User Management

- `GET /students` - List all students (admin only)
- `POST /add-student` - Add new student (admin only)
- `PUT /update-student/<id>` - Update student information (admin only)
- `DELETE /delete-student/<id>` - Remove student (admin only)

### Analytics & Reporting

- `GET /admin-chart` - Admin dashboard analytics
- `GET /user-chart` - User performance analytics
- `GET /generate-admin-report` - Generate admin CSV report
- `GET /generate-user-report` - Generate user CSV report
- `GET /download-report/<filename>` - Download generated reports

## 🎯 Key Components

### Frontend Components

- **QuizComponent**: Core quiz-taking interface with timer and navigation
- **Sidebar**: Navigation component for student dashboard
- **Charts**: Various Chart.js visualizations for analytics
- **AdminList**: Student management interface for administrators

### Backend Services

- **Authentication Service**: JWT token management and validation
- **Quiz Service**: Quiz creation, retrieval, and scoring logic
- **Reporting Service**: CSV generation and data export
- **Email Service**: Automated notifications and communications

## 🔒 Security Features

- **Password Hashing**: PBKDF2 with SHA256 for secure password storage
- **JWT Tokens**: Secure authentication with expiration handling
- **Role-based Access**: Different permission levels for students and admins
- **Input Validation**: Comprehensive request validation and sanitization
- **CORS Protection**: Configured for development environment

## 📈 Performance & Scalability

- **Database Indexing**: Optimized queries with proper relationships
- **Background Processing**: Celery tasks for heavy operations
- **Redis Caching**: Session and report caching for improved performance
- **Efficient Queries**: Optimized database queries with joins
- **Asynchronous Operations**: Non-blocking report generation

## 🧪 Testing & Development

### Development Mode

- Flask runs in debug mode for development
- Hot reload enabled for Vue.js development
- Detailed error messages and stack traces

### Production Considerations

- Disable debug mode in production
- Use production-grade database (PostgreSQL/MySQL)
- Implement proper logging and monitoring
- Set up HTTPS and security headers
- Configure production Redis settings

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:

1. Check the existing documentation
2. Review the code comments
3. Create an issue in the repository

## 🔄 Updates & Maintenance

- **Monthly Reports**: Automatically generated on the 1st of each month
- **Background Tasks**: Celery handles report generation and cleanup
- **Database Maintenance**: Regular cleanup of old data and sessions
- **Security Updates**: Regular dependency updates and security patches

---

**Note**: This is a comprehensive quiz management system designed for educational institutions. The system handles user authentication, quiz creation and taking, performance tracking, and detailed reporting with a modern, responsive web interface.
