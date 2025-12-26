# 🚀 SCALABLE SAAS BACKEND WITH MULTI-TENANCY

A complete, production-ready FastAPI backend for SaaS applications featuring:

✅ **Multi-tenant Architecture** - Complete data isolation per tenant
✅ **JWT Authentication** - Tenant-specific claims and security
✅ **Subscription Plans** - Feature flags and usage limits
✅ **API Rate Limiting** - Per-tenant request throttling
✅ **Webhooks** - Third-party integrations
✅ **Domain-Driven Design** - Clean, modular code structure
✅ **SQLite + Alembic** - Easy local development
✅ **Production-Ready** - Docker, error handling, logging

---

## 📦 WHAT'S INCLUDED

### Core Application
- **11 Python Modules** with clean architecture
- **7 API Endpoint Groups** (Auth, Tenants, Users, Subscriptions, Webhooks, Health)
- **4 Domain Services** (Users, Tenants, Billing, Webhooks)
- **Complete Database Models** with proper relationships
- **Middleware Layer** for tenant context injection
- **Security Implementation** (JWT, password hashing, rate limiting)

### Configuration & Setup
- `requirements.txt` - All Python dependencies
- `.env.example` - Environment variables template
- `alembic.ini` - Database migration config
- `Dockerfile` & `docker-compose.yml` - Container support
- `startup.py` - One-command setup and run

### Documentation
- `README.md` - Full project documentation
- `QUICKSTART.md` - Quick start guide
- `SETUP_GUIDE.md` - Detailed installation instructions
- `PROJECT_STRUCTURE.md` - Architecture and design patterns

### Examples & Testing
- `example_usage.py` - Complete API usage examples
- `test_app.py` - Unit and integration tests

---

## 🗁️ PROJECT STRUCTURE

```
app/
├── api/                 # REST API endpoints
│   ├── auth.py         # Login & registration
│   ├── tenants.py      # Organization management
│   ├── users.py        # User CRUD operations
│   ├── subscriptions.py # Billing & plans
│   ├── webhooks.py     # Webhook management
│   └── health.py       # Health checks
├── core/               # Core application logic
│   ├── config.py       # Settings management
│   ├── database.py     # Database setup
│   ├── schemas.py      # Pydantic validation models
│   └── security.py     # JWT & password hashing
├── domains/            # Domain-driven services
│   ├── users/          # User business logic
│   ├── tenants/        # Tenant operations
│   ├── billing/        # Subscription management
│   └── webhooks/       # Webhook handling
├── middleware/         # HTTP middleware
│   └── tenant_context.py # Tenant extraction
├── models/             # SQLAlchemy ORM models
└── utils/              # Utility functions

main.py                # Application factory
startup.py             # Quick start script
```

---

## 🎯 KEY FEATURES EXPLAINED

### 1. Multi-Tenancy
Each tenant (organization) has completely isolated data:
- Separate users, subscriptions, webhooks
- Tenant-aware database queries
- Middleware-based context injection
- JWT tokens include tenant_id

### 2. Authentication
JWT-based auth with tenant claims:
```json
{
  "sub": "user_id",
  "tenant_id": "tenant_id",
  "email": "user@example.com",
  "exp": 1234567890
}
```

### 3. Subscription Plans
Three built-in plans with different limits:
- **FREE**: 1 user, 1 project, 1K API calls/day
- **PRO**: 5 users, 10 projects, 50K API calls/day
- **ENTERPRISE**: 100 users, 100 projects, 1M API calls/day

Feature flags: `basic_api`, `webhooks`, `priority_support`, `sso`, etc.

### 4. API Rate Limiting
- Per-IP request throttling with SlowAPI
- Configurable requests per time period
- Returns 429 status when exceeded

### 5. Webhooks
Event-driven integrations:
- Create webhooks per tenant
- Subscribe to specific events
- HMAC secret signing
- Manage subscribed events

---

## 🚀 QUICK START

### 1. Install & Setup (5 minutes)

```bash
# Navigate to project
cd "Scalable SaaS Backend with Multi-Tenancy"

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from app.core.database import init_db; init_db()"

# Start server
python startup.py
```

### 2. Access the API

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **API**: http://localhost:8000

### 3. Test with curl

```bash
# Create tenant
curl -X POST http://localhost:8000/api/v1/tenants/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","slug":"test"}'

# Register user
curl -X POST "http://localhost:8000/api/v1/auth/register?tenant_slug=test" \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","username":"john","password":"Pass123!"}'

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login?tenant_slug=test" \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","password":"Pass123!"}'

# Use token (replace TOKEN)
curl -X GET http://localhost:8000/api/v1/users/ \
  -H "Authorization: Bearer TOKEN"
```

### 4. Run Full Example

```bash
python example_usage.py
```

---

## 📚 API ENDPOINTS

### Authentication (No Auth Required)
```
POST   /api/v1/auth/login              Login user
POST   /api/v1/auth/register           Register new user
```

### Tenants (Auth Required)
```
POST   /api/v1/tenants/                Create tenant
GET    /api/v1/tenants/{id}            Get tenant
PUT    /api/v1/tenants/{id}            Update tenant
DELETE /api/v1/tenants/{id}            Delete tenant
```

### Users (Auth Required)
```
POST   /api/v1/users/                  Create user
GET    /api/v1/users/                  List users
GET    /api/v1/users/me                Get current user
GET    /api/v1/users/{id}              Get user
PUT    /api/v1/users/{id}              Update user
DELETE /api/v1/users/{id}              Delete user
```

### Subscriptions (Auth Required)
```
GET    /api/v1/subscriptions/me        Get subscription
PUT    /api/v1/subscriptions/me        Update subscription
GET    /api/v1/subscriptions/me/features/{feature}  Check feature
GET    /api/v1/subscriptions/me/limits Get plan limits
```

### Webhooks (Auth Required)
```
POST   /api/v1/webhooks/               Create webhook
GET    /api/v1/webhooks/               List webhooks
GET    /api/v1/webhooks/{id}           Get webhook
PUT    /api/v1/webhooks/{id}           Update webhook
DELETE /api/v1/webhooks/{id}           Delete webhook
POST   /api/v1/webhooks/{id}/regenerate-secret  New secret
```

---

## 💾 DATABASE

### Models (SQLite by default, PostgreSQL for production)
- **Tenants** - Organizations with isolation
- **Users** - Per-tenant users
- **Subscriptions** - Plan and limits
- **Webhooks** - Event subscriptions
- **Audit Logs** - Activity tracking

### Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## 🧪 TESTING

### Run Tests
```bash
pip install pytest
pytest test_app.py -v
```

### Test Coverage
```bash
pip install pytest-cov
pytest test_app.py --cov=app --cov-report=html
```

### Test Categories
- Security (password hashing, JWT)
- Tenant isolation
- User management
- Billing/subscriptions
- Full workflow integration

---

## 🐳 DOCKER

### Build and Run
```bash
docker build -t saas-backend .
docker run -p 8000:8000 saas-backend
```

### With Docker Compose
```bash
docker-compose up
```

---

## 🔐 SECURITY CONSIDERATIONS

### Development
- SECRET_KEY changes automatically
- SQLite for local testing
- Debug mode enabled

### Production Checklist
- [ ] Change SECRET_KEY to random value
- [ ] Set DEBUG=False
- [ ] Use HTTPS only
- [ ] Switch to PostgreSQL
- [ ] Configure CORS origins
- [ ] Implement request logging
- [ ] Enable monitoring
- [ ] Set up backups
- [ ] Use environment variables
- [ ] Implement audit logging

---

## 📈 SCALING & EXTENDING

### Add Custom Endpoints
1. Create router in `app/api/`
2. Create service in `app/domains/`
3. Add schemas to `app/core/schemas.py`
4. Register in `app/api/__init__.py`

### Add Database Fields
1. Modify models in `app/models/__init__.py`
2. Create migration: `alembic revision --autogenerate`
3. Apply: `alembic upgrade head`

### Switch to PostgreSQL
```bash
# Update .env
DATABASE_URL=postgresql://user:password@localhost:5432/saas_db

# Install driver
pip install psycopg2-binary

# Run migrations
alembic upgrade head
```

### Add Authentication Methods
- Modify `app/core/security.py`
- Add new login endpoints in `app/api/auth.py`
- Support OAuth, SAML, etc.

---

## 📖 DOCUMENTATION FILES

| File | Purpose |
|------|---------|
| `README.md` | Full documentation & features |
| `QUICKSTART.md` | Quick start guide |
| `SETUP_GUIDE.md` | Detailed installation |
| `PROJECT_STRUCTURE.md` | Architecture overview |
| `example_usage.py` | API usage examples |
| `test_app.py` | Unit tests |

---

## 🛠️ TECHNOLOGY STACK

**Backend Framework**
- FastAPI - Modern web framework
- Uvicorn - ASGI server
- Pydantic - Data validation

**Database**
- SQLAlchemy - ORM
- Alembic - Migrations
- SQLite/PostgreSQL

**Security**
- PyJWT - JWT tokens
- passlib - Password hashing (bcrypt)
- python-jose - Token handling

**Additional**
- SlowAPI - Rate limiting
- Starlette - ASGI toolkit
- httpx - HTTP client

---

## 📋 REQUIREMENTS

- Python 3.8+
- pip or conda
- 200MB disk space
- Internet connection (for dependencies)

---

## 🎓 LEARNING OUTCOMES

By exploring this project, you'll learn:

✅ FastAPI application structure
✅ Multi-tenancy architecture patterns
✅ JWT authentication and security
✅ SQLAlchemy ORM and relationships
✅ Database migrations with Alembic
✅ Domain-driven design principles
✅ API endpoint design
✅ Middleware implementation
✅ Docker containerization
✅ Testing with pytest
✅ Production deployment strategies
✅ Rate limiting and throttling
✅ Webhook event handling
✅ Feature flagging systems

---

## 🤝 SUPPORT & RESOURCES

### Official Documentation
- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy](https://docs.sqlalchemy.org/)
- [Alembic](https://alembic.sqlalchemy.org/)
- [PyJWT](https://pyjwt.readthedocs.io/)

### Troubleshooting
See `SETUP_GUIDE.md` for common issues and solutions.

---

## 📝 LICENSE

MIT License - Free to use and modify

---

## ✨ SUMMARY

This is a **complete, production-ready FastAPI backend** with:

- ✅ Full multi-tenancy support
- ✅ Complete authentication system
- ✅ Subscription & billing management
- ✅ Webhook integration support
- ✅ Clean, modular code structure
- ✅ Database migrations
- ✅ Comprehensive documentation
- ✅ Example code and tests
- ✅ Docker support
- ✅ Production deployment guidance

**Get started in 5 minutes with `python startup.py`**

---

**Built with ❤️ for building scalable SaaS applications**
