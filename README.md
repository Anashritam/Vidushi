# Vidushi Sanskrit Translator

A full-stack web application for Sanskrit-English translation with user authentication, translation history, and educational content.

## 🚀 Features

- **Translation Engine**: Deterministic Sanskrit-English translation with grammatical analysis
- **User Authentication**: JWT-based auth with registration, login, and profile management  
- **Translation History**: Save and manage translation records with search and filtering
- **Educational Content**: Grammar guides and curated blog posts about Sanskrit literature
- **Responsive Design**: Clean static frontend with dynamic API integration

## 🛠️ Tech Stack

**Backend:**
- FastAPI (async Python web framework)
- SQLAlchemy 2.0 (async ORM) + Alembic (migrations)
- JWT authentication with bcrypt password hashing
- SQLite (development) / PostgreSQL (production)

**Frontend:**
- Vanilla HTML/CSS/JavaScript
- Static file serving with API integration

## 📁 Project Structure

```
vidushi/
├── backend/
│   ├── app/
│   │   ├── api/v1/routes/     # API endpoints
│   │   ├── core/              # Config, security, logging
│   │   ├── db/                # Database session```migrations  
│   │   ├── models/            # SQLAlchemy models```  │   ├── schemas/           # Pydantic models
│   │   └── services/          # Business logic
│   ├── tests/                 # Test suite```  └── alembic/              # Database migrations
└── frontend/
    ├── assets/               # CSS, JS, images```  └── *.html               # Static pages````
```
## ⚡ Quick Start

### Prerequisites
- Python 3.11+
- Node.js (optional, for frontend tooling)

### Setup

1. **Clone & Install**
   ```bash
   git clone <repository-url>
   cd vidushi
   python -m venv .venv
   source .venv/bin/activate  # Windows```venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your settings:
   # - JWTSECRET=your-secret-key
   # - DATABASEURL=sqlite+aiosqlite:///./```.db
   ```

3. **Database Setup**
   ```bash
   cd backend
   alembic upgrade head
   ```

4. **Run Development Server**
   ```bash
   uvicorn app.main:app --reload
   ```

Visit `http://localhost:8000` for the API docs and `frontend/index.html` for the web interface.

## 🔧 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login  
- `GET /api/v1/auth/me` - Get user profile
- `POST /api/v1/auth/refresh` - Refresh tokens

### Translation
- `POST /api/v1/translate` - Translate text with optional history save
- `GET /api/v1/history` - Get translation history (authenticated)
- `DELETE /api/v1/history/{id}` - Delete translation record

### Content
- `GET /api/v1/blogs` - List blog posts with filters
- `GET /api/v1/health` - Health check

## 🧪 Testing

```bash
cd backend
pytest                    # Run all tests
pytest tests/test_auth.py  # Run specific test file
```

## 🚀 Deployment

### Production Setup (Render + Neon)

1. **Database**: Create Neon PostgreSQL instance
2. **Backend**: Deploy to Render with environment variables
3. **Frontend**: Serve static files via CDN or web server

### Environment Variables
```env
APPNAME=vidushi-translator
APPENV=production
DATABASEURL=postgresql+asyncpg://user:pass```st:5432/db
JWTSECRET=secure-random-string
CORSORIGINS=https://yourdomain.com
```

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

***

**Note**: This is an educational project focused on Sanskrit language learning and preservation. Translation accuracy improves with usage and feedback.
