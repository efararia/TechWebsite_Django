# Tech Blog - Modern Django Blog Platform

A production-ready, feature-rich tech blog built with Django 5.x, featuring modern UI, advanced comment system, SEO optimization, and comprehensive admin dashboard.

## 🚀 Features

### Core Features
- **User Management**
  - Custom user model with profile support
  - Social authentication (Google, GitHub)
  - Email verification & password reset
  - Two-factor authentication for admins
  - User activity tracking

- **Blog System**
  - Rich text editor for content creation
  - Code syntax highlighting
  - Draft, Published, and Scheduled post status
  - Automatic reading time calculation
  - SEO-optimized with meta tags
  - Featured posts & categories
  - Hierarchical categories
  - Tag system
  - Post series/collections

- **Comment System**
  - Nested comments (3 levels)
  - Comment moderation
  - Like/Dislike functionality
  - Spam detection
  - Edit within 5 minutes
  - Report abuse feature
  - Markdown support

- **Search & Discovery**
  - Full-text search
  - Filter by category, tag, date
  - Related posts suggestion
  - Popular posts widget
  - Trending topics

- **SEO & Performance**
  - Auto-generated sitemap
  - Open Graph & Twitter Card tags
  - JSON-LD structured data
  - RSS/Atom feed
  - Redis caching
  - Image optimization
  - Lazy loading

- **Admin Dashboard**
  - Custom analytics dashboard
  - Statistics & charts
  - Comment moderation panel
  - Media library
  - Bulk actions

## 🛠️ Tech Stack

### Backend
- Django 5.0.6
- PostgreSQL 15+
- Django REST Framework
- Celery + Redis
- django-allauth
- django-taggit
- django-mptt

### Frontend
- Django Templates
- Tailwind CSS (or Bootstrap 5)
- Alpine.js
- Chart.js
- HTMX

## 📋 Prerequisites

- Python 3.12+
- PostgreSQL 15+
- Redis 7+
- pip

## 🔧 Installation

### Local Development

1. **Clone the repository**
```bash
git clone <repository-url>
cd tech_blog
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements/development.txt
```

4. **Setup environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Create database**
```bash
createdb tech_blog
```

6. **Run migrations**
```bash
python manage.py migrate
```

7. **Create superuser**
```bash
python manage.py createsuperuser
```

8. **Collect static files**
```bash
python manage.py collectstatic
```

9. **Run development server**
```bash
python manage.py runserver
```

Visit `http://localhost:8000` for the blog and `http://localhost:8000/admin` for admin panel.

### Docker

The `web` service automatically runs `migrate` and `collectstatic` on startup,
so no manual migration step is needed.

**Production-like stack** (gunicorn + celery + celery-beat):
```bash
docker compose up -d --build
```

**Development stack** (runserver with auto-reload):
```bash
docker compose -f docker-compose.dev.yml up -d --build
```

**Create a superuser** (after the stack is up):
```bash
docker compose exec web python manage.py createsuperuser
```

Visit `http://localhost:8000` for the blog and `http://localhost:8000/admin` for the admin panel.

> For a real production deployment, set a strong `SECRET_KEY` in `.env` and
> `SECURE_SSL_REDIRECT=True` (behind TLS / a reverse proxy). The defaults in
> `.env` are tuned for local HTTP access.

## 🎯 Using Makefile

```bash
make help              # Show available commands
make install           # Install dependencies
make migrate           # Run migrations
make makemigrations    # Create migrations
make run               # Run development server
make test              # Run tests
make shell             # Open Django shell
make createsuperuser   # Create admin user
make clean             # Remove cache files
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=apps --cov-report=html

# Run specific test file
pytest tests/test_blog.py
```

## 📦 Project Structure

```
tech_blog/
├── apps/
│   ├── accounts/          # User management
│   ├── blog/              # Blog posts & categories
│   ├── comments/          # Comment system
│   ├── core/              # Shared utilities
│   └── dashboard/         # Admin dashboard
├── config/
│   ├── settings/          # Django settings
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py
│   ├── wsgi.py
│   └── celery.py
├── static/                # Static files
├── media/                 # User uploads
├── templates/             # HTML templates
├── requirements/          # Python dependencies
├── tests/                 # Test files
├── logs/                  # Application logs
├── manage.py
├── Makefile
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🔐 Environment Variables

Key environment variables (see `.env.example` for complete list):

```bash
# Django
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=tech_blog
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379/0

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Social Auth
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
```

## 🚀 Deployment to Liara

1. **Install Liara CLI**
```bash
npm install -g @liara/cli
```

2. **Login to Liara**
```bash
liara login
```

3. **Create app**
```bash
liara create --app tech-blog --platform django
```

4. **Deploy**
```bash
liara deploy --app tech-blog
```

5. **Set environment variables**
```bash
liara env:set SECRET_KEY=your-secret-key --app tech-blog
liara env:set DEBUG=False --app tech-blog
# Set other production variables
```

6. **Run migrations**
```bash
liara deploy:logs --app tech-blog
```

## 📝 Background Tasks (Celery)

Start Celery worker:
```bash
celery -A config worker -l info
```

Start Celery beat (scheduler):
```bash
celery -A config beat -l info
```

Scheduled tasks:
- **Weekly Newsletter**: Every Monday at 9 AM
- **Publish Scheduled Posts**: Every 5 minutes

## 🎨 Customization

### Adding a new app
```bash
python manage.py startapp myapp apps/myapp
```

### Creating migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Loading sample data
```bash
python manage.py loaddata fixtures/sample_data.json
```

## 📚 API Documentation

REST API is available at `/api/`

Endpoints:
- `GET /api/posts/` - List all posts
- `GET /api/posts/{id}/` - Post detail
- `GET /api/posts/featured/` - Featured posts
- `GET /api/posts/popular/` - Popular posts
- `GET /api/categories/` - List categories

## 🐛 Troubleshooting

### Database connection error
```bash
# Check PostgreSQL is running
pg_isready

# Reset database
dropdb tech_blog
createdb tech_blog
python manage.py migrate
```

### Redis connection error
```bash
# Check Redis is running
redis-cli ping

# Restart Redis
redis-server
```

### Static files not loading
```bash
python manage.py collectstatic --clear
```

## 📄 License

This project is licensed under the MIT License.

## 👥 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📧 Contact

For questions or support, please open an issue on GitHub.

## 🙏 Acknowledgments

- Django community
- All contributors
- Open source packages used in this project
#   T e c h W e b s i t e - D j a n g o  
 