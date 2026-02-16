# ContentForge - AI-Powered Content Services

A production-grade AI content generation platform built with FastAPI and React. Generate blog posts, social media content, product descriptions, email campaigns, and more using Claude AI.

<img width="1470" height="810" alt="Screenshot 2026-02-16 at 12 38 14 PM" src="https://github.com/user-attachments/assets/6b1cc251-5a64-489a-bc13-3b8932eb53c6" />
<img width="1470" height="833" alt="Screenshot 2026-02-16 at 12 38 27 PM" src="https://github.com/user-attachments/assets/2abd7d26-343a-4577-b13c-c2dcfa894102" />


## Features

- 🤖 **AI-Powered Generation** - Leverages Claude Sonnet 4.5 for high-quality content
- 📝 **8 Content Types** - Blog posts, social media, product descriptions, emails, landing pages, ads, scripts, newsletters
- 🎨 **Modern UI** - Distinctive brutalist-meets-modern design with smooth animations
- ⚡ **Fast API** - Built with FastAPI for high performance
- 🔐 **Authentication Ready** - JWT-based auth system included
- 💾 **Database Support** - PostgreSQL with SQLAlchemy ORM
- 📊 **Usage Analytics** - Track generation metrics and statistics
- 🐳 **Docker Ready** - Full Docker Compose setup for easy deployment

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Anthropic Claude API** - AI content generation
- **PostgreSQL** - Database
- **SQLAlchemy** - ORM
- **Redis** - Caching and rate limiting
- **Uvicorn** - ASGI server

### Frontend
- **React 18** - UI library
- **Vite** - Build tool
- **React Hot Toast** - Notifications
- **Custom CSS** - No framework dependencies

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or use Docker)
- Redis (or use Docker)
- Anthropic API key

## Quick Start with Docker

1. **Clone and setup environment**
```bash
cd contentforge
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

2. **Add your Anthropic API key to backend/.env**
```bash
ANTHROPIC_API_KEY=your_api_key_here
```

3. **Start all services**
```bash
docker-compose up -d
```

4. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Manual Setup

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

4. **Setup environment variables**
```bash
cp .env.example .env
```

Edit `.env` and add your configuration:
- `ANTHROPIC_API_KEY` - Your Anthropic API key (required)
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SECRET_KEY` - JWT secret key

5. **Initialize database** (if using PostgreSQL)
```bash
# Create database
createdb contentforge

# Run migrations (optional - tables will be created automatically)
alembic upgrade head
```

6. **Run the backend**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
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

3. **Setup environment variables**
```bash
cp .env.example .env
```

Edit `.env`:
```
VITE_API_URL=http://localhost:8000
```

4. **Run the development server**
```bash
npm run dev
```

5. **Access the application**
```
http://localhost:3000
```

## Project Structure

```
contentforge/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── models.py            # Database models
│   ├── database.py          # Database connection
│   ├── auth.py              # Authentication utilities
│   ├── requirements.txt     # Python dependencies
│   ├── Dockerfile          # Backend Docker image
│   └── .env.example        # Environment template
├── frontend/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API services
│   │   ├── App.jsx         # Main app component
│   │   └── main.jsx        # Entry point
│   ├── package.json        # Node dependencies
│   ├── vite.config.js      # Vite configuration
│   └── .env.example        # Environment template
├── docker-compose.yml      # Docker orchestration
└── README.md              # This file
```

## API Endpoints

### Content Generation
- `POST /api/v1/generate` - Generate content
- `GET /api/v1/content-types` - Get available content types
- `GET /api/v1/stats` - Get usage statistics

### Health & Status
- `GET /` - Basic health check
- `GET /health` - Detailed health check
- `GET /docs` - Interactive API documentation

## Usage Example

### API Request
```bash
curl -X POST "http://localhost:8000/api/v1/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "content_type": "blog",
    "topic": "AI productivity tools",
    "tone": "professional",
    "audience": "Tech entrepreneurs",
    "keywords": "AI, productivity, automation",
    "word_count": 1000
  }'
```

### Frontend Usage
1. Select a content type from the service grid
2. Fill in the form with your requirements
3. Click "Generate Content"
4. Copy or download the generated content

## Content Types

| Type | Description | Typical Length | Price Range |
|------|-------------|----------------|-------------|
| Blog Post | SEO-optimized articles | 1000-1500 words | $150-500 |
| Social Media | Platform-ready posts | Multiple variations | $50-200 |
| Product Description | Persuasive product copy | 200-400 words | $30-150 |
| Email Campaign | Complete email copy | 300-600 words | $100-400 |
| Landing Page | Conversion-focused copy | 500-800 words | $200-600 |
| Ad Copy | High-converting ads | Short variations | $75-250 |
| Video Script | Engaging scripts | 500-1000 words | $150-400 |
| Newsletter | Email newsletters | 400-700 words | $100-350 |

## Configuration

### Backend Environment Variables

```bash
# API Settings
API_V1_STR=/api/v1
PROJECT_NAME=ContentForge API

# Anthropic
ANTHROPIC_API_KEY=your_key_here
ANTHROPIC_MODEL=claude-sonnet-4-20250514

# Database
DATABASE_URL=postgresql://user:pass@localhost/contentforge

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

### Frontend Environment Variables

```bash
VITE_API_URL=http://localhost:8000
```

## Production Deployment

### Backend
1. Set `DEBUG=False` in environment
2. Use production-grade database
3. Enable Redis for caching
4. Set strong `SECRET_KEY`
5. Configure CORS properly
6. Use HTTPS
7. Set up rate limiting

### Frontend
1. Build for production: `npm run build`
2. Serve with nginx or similar
3. Enable compression
4. Configure CDN for static assets
5. Set proper API URL

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

## Monitoring

- Check `/health` endpoint for service status
- Monitor `/api/v1/stats` for usage metrics
- Set up logging aggregation
- Configure error tracking (e.g., Sentry)

## Pricing Tiers

### Pay Per Project
- Single content piece
- 1 revision round
- 48-hour delivery
- **$50+**

### Content Package
- 8 pieces/month
- Unlimited revisions
- 24-hour delivery
- Strategy consultation
- **$800/month**

### Enterprise Retainer
- Unlimited content
- Dedicated strategist
- Same-day delivery
- Full marketing suite
- **$3,000+/month**

## Security

- JWT authentication ready
- API key support
- Rate limiting configured
- Input validation
- SQL injection protection
- XSS prevention

## Performance

- FastAPI async support
- Redis caching ready
- Database connection pooling
- Optimized queries
- Frontend code splitting

## Troubleshooting

### Backend won't start
- Check Anthropic API key is set
- Verify database connection
- Ensure Python 3.11+ is installed

### Frontend can't connect to API
- Verify `VITE_API_URL` is correct
- Check CORS configuration
- Ensure backend is running

### Database errors
- Check PostgreSQL is running
- Verify connection string
- Run migrations

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - feel free to use this for your own projects

## Support

For issues and questions:
- Open an issue on GitHub
- Check API documentation at `/docs`
- Review error logs

## Roadmap

- [ ] User authentication UI
- [ ] Payment integration (Stripe)
- [ ] Content history/library
- [ ] Multi-language support
- [ ] Bulk generation
- [ ] API rate limiting UI
- [ ] Analytics dashboard
- [ ] Content templates
- [ ] Team collaboration features
- [ ] White-label options

## Credits

Built with:
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/)
- [Anthropic Claude](https://www.anthropic.com/)
- [Vite](https://vitejs.dev/)

---

**ContentForge** - Professional Content, AI-Powered 🚀
