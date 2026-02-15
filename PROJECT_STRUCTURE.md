# ContentForge Project Structure

```
contentforge/
│
├── 📄 README.md                    # Comprehensive documentation
├── 📄 docker-compose.yml           # Docker orchestration
├── 📄 .gitignore                   # Git ignore rules
├── 🚀 start.sh                     # Quick start script
│
├── 🔧 backend/                     # FastAPI Backend
│   ├── main.py                     # Main application & API endpoints
│   ├── config.py                   # Configuration management
│   ├── models.py                   # Database models (SQLAlchemy)
│   ├── database.py                 # Database connection
│   ├── auth.py                     # JWT authentication
│   ├── requirements.txt            # Python dependencies
│   ├── Dockerfile                  # Backend Docker image
│   └── .env.example                # Environment template
│
└── 🎨 frontend/                    # React Frontend
    ├── public/
    ├── src/
    │   ├── components/
    │   │   ├── Header.jsx          # Navigation header
    │   │   ├── Header.css
    │   │   ├── Hero.jsx            # Hero section
    │   │   ├── Hero.css
    │   │   ├── ServiceGrid.jsx     # Service cards
    │   │   ├── ServiceGrid.css
    │   │   ├── ContentGenerator.jsx # Main form
    │   │   ├── ContentGenerator.css
    │   │   ├── OutputDisplay.jsx   # Results display
    │   │   ├── OutputDisplay.css
    │   │   ├── PricingSection.jsx  # Pricing tiers
    │   │   ├── PricingSection.css
    │   │   ├── StatsSection.jsx    # Statistics
    │   │   ├── StatsSection.css
    │   │   ├── Footer.jsx          # Footer
    │   │   ├── Footer.css
    │   │   ├── LoadingOverlay.jsx  # Loading state
    │   │   └── LoadingOverlay.css
    │   ├── services/
    │   │   └── api.js              # API service layer
    │   ├── App.jsx                 # Main app component
    │   ├── App.css                 # Global styles
    │   ├── main.jsx                # Entry point
    │   └── index.css               # Base CSS
    ├── index.html                  # HTML template
    ├── package.json                # Node dependencies
    ├── vite.config.js              # Vite configuration
    ├── Dockerfile                  # Frontend Docker image
    └── .env.example                # Environment template
```

## File Count Summary

- **Backend Files:** 8 core files
  - 5 Python modules
  - 1 requirements file
  - 1 Dockerfile
  - 1 environment template

- **Frontend Files:** 30+ files
  - 14 React components
  - 14 CSS modules
  - 1 API service
  - 5 configuration files

- **Total Lines of Code:** ~3,500+ lines

## Key Technologies

### Backend Stack
- **FastAPI** - Modern, fast web framework
- **Anthropic Claude API** - AI content generation
- **PostgreSQL** - Relational database
- **SQLAlchemy** - Python SQL toolkit and ORM
- **Redis** - Caching and session management
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation
- **Python-Jose** - JWT tokens
- **Alembic** - Database migrations

### Frontend Stack
- **React 18** - UI library
- **Vite** - Next generation frontend tooling
- **React Hot Toast** - Notifications
- **Custom CSS** - No framework overhead
- **Fetch API** - HTTP requests

### DevOps
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **PostgreSQL** - Production database
- **Redis** - Cache and queue

## Component Breakdown

### Backend Components

1. **main.py** - Core API
   - 8 content generation prompts
   - Content generation endpoint
   - Stats and analytics
   - Health checks
   - CORS middleware

2. **models.py** - Database Schema
   - User model
   - ContentGeneration model
   - Subscription model
   - ApiKey model
   - UsageLog model

3. **auth.py** - Security
   - Password hashing
   - JWT token creation
   - Token validation
   - User authentication

4. **config.py** - Configuration
   - Environment variables
   - API settings
   - Database URLs
   - Security settings

### Frontend Components

1. **App.jsx** - Main orchestrator
   - State management
   - API integration
   - Component coordination

2. **ServiceGrid** - Service display
   - 8 content types
   - Interactive cards
   - Selection handling

3. **ContentGenerator** - Form interface
   - Multi-step form
   - Validation
   - Submission handling

4. **OutputDisplay** - Results
   - Content preview
   - Copy/download actions
   - Metadata display

5. **PricingSection** - Pricing tiers
   - 3 pricing plans
   - Feature comparison
   - CTA buttons

## API Endpoints

```
GET  /                      # Health check
GET  /health               # Detailed health
GET  /api/v1/content-types # Available types
GET  /api/v1/stats         # Usage statistics
POST /api/v1/generate      # Generate content
```

## Database Schema

```sql
users
- id, email, username, hashed_password
- full_name, is_active, is_superuser
- created_at, updated_at

content_generations
- id, user_id, content_type
- topic, tone, audience, keywords
- generated_content, word_count
- response_time, model_used
- created_at

subscriptions
- id, user_id, plan_type, status
- credits_remaining, monthly_limit
- price, start_date, end_date

api_keys
- id, user_id, key, name
- is_active, last_used

usage_logs
- id, user_id, endpoint, method
- status_code, response_time
```

## Environment Variables

### Backend (.env)
```
ANTHROPIC_API_KEY=sk-ant-xxx
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
SECRET_KEY=xxx
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
```

## Docker Services

1. **postgres** - PostgreSQL 15
2. **redis** - Redis 7
3. **backend** - FastAPI app
4. **frontend** - React app

All services configured with health checks and proper networking.
