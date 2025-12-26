# SaaS Backend with Multi-Tenancy

A production-ready FastAPI backend for SaaS applications with multi-tenant support.

## Features

- **Multi-Tenant Architecture**: Complete tenant isolation with tenant-aware queries
- **Authentication**: JWT-based authentication with tenant-specific claims
- **Subscription Plans**: Support for multiple subscription tiers with feature flags
- **API Rate Limiting**: Per-tenant rate limiting using SlowAPI
- **Webhooks**: Third-party integrations with webhook support per tenant
- **Clean Domain-Driven Design**: Organized into domain modules (users, tenants, billing, webhooks)
- **Database**: SQLite with SQLAlchemy ORM and Alembic for migrations
- **Middleware**: Tenant context injection for all requests
- **CRUD Operations**: Full CRUD endpoints for all entities

## Project Structure

```
app/
├── api/                    # API routes and endpoints
│   ├── auth.py            # Authentication endpoints
│   ├── tenants.py         # Tenant management
│   ├── users.py           # User management
│   ├── subscriptions.py    # Billing/subscriptions
│   ├── webhooks.py        # Webhooks management
│   └── health.py          # Health checks
├── core/
│   ├── config.py          # Configuration settings
│   ├── database.py        # Database setup
│   ├── schemas.py         # Pydantic schemas
│   └── security.py        # JWT and password hashing
├── domains/               # Domain-driven modules
│   ├── users/
│   │   └── service.py     # User business logic
│   ├── tenants/
│   │   └── service.py     # Tenant business logic
│   ├── billing/
│   │   └── service.py     # Billing business logic
│   └── webhooks/
│       └── service.py     # Webhook business logic
├── middleware/            # Custom middleware
│   ├── __init__.py        # Middleware classes
│   └── tenant_context.py  # Tenant context handling
├── models/                # SQLAlchemy models
│   └── __init__.py        # Database models
├── utils/                 # Utility functions
│   ├── helpers.py         # Helper functions
│   └── rate_limit.py      # Rate limiting utilities
└── __init__.py

migrations/               # Alembic migrations
main.py                  # Application entry point
```

## Setup

### Prerequisites

- Python 3.8+
- pip or conda

### Installation

1. **Clone or create the project**
   ```bash
   cd "Scalable SaaS Backend with Multi-Tenancy"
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
   ```bash
   copy .env.example .env
   # Edit .env and change SECRET_KEY to a random value
   ```

5. **Initialize database**
   ```bash
   python main.py
   # Or manually: python -c "from app.core.database import init_db; init_db()"
   ```

### Running the Application

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## API Endpoints

### Authentication

- `POST /api/v1/auth/login?tenant_slug={slug}` - Login user
- `POST /api/v1/auth/register?tenant_slug={slug}` - Register new user

### Tenants

- `POST /api/v1/tenants/` - Create tenant
- `GET /api/v1/tenants/{tenant_id}` - Get tenant details
- `PUT /api/v1/tenants/{tenant_id}` - Update tenant
- `DELETE /api/v1/tenants/{tenant_id}` - Delete tenant

### Users

- `POST /api/v1/users/` - Create user in tenant
- `GET /api/v1/users/` - List tenant users
- `GET /api/v1/users/me` - Get current user
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Delete user

### Subscriptions

- `GET /api/v1/subscriptions/me` - Get tenant subscription
- `PUT /api/v1/subscriptions/me` - Update subscription (upgrade plan)
- `GET /api/v1/subscriptions/me/features/{feature}` - Check feature access
- `GET /api/v1/subscriptions/me/limits` - Get plan limits

### Webhooks

- `POST /api/v1/webhooks/` - Create webhook
- `GET /api/v1/webhooks/` - List webhooks
- `GET /api/v1/webhooks/{webhook_id}` - Get webhook details
- `PUT /api/v1/webhooks/{webhook_id}` - Update webhook
- `DELETE /api/v1/webhooks/{webhook_id}` - Delete webhook
- `POST /api/v1/webhooks/{webhook_id}/regenerate-secret` - Regenerate secret

## Usage Examples

### 1. Create a Tenant

```bash
curl -X POST http://localhost:8000/api/v1/tenants/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Acme Corporation",
    "slug": "acme",
    "description": "Our first tenant"
  }'
```

### 2. Register User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register?tenant_slug=acme" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@acme.com",
    "username": "john",
    "password": "securepassword123"
  }'
```

### 3. Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login?tenant_slug=acme" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@acme.com",
    "password": "securepassword123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user_id": "uuid",
  "tenant_id": "uuid"
}
```

### 4. Use Protected Endpoint

```bash
curl -X GET http://localhost:8000/api/v1/users/ \
  -H "Authorization: Bearer eyJhbGc..."
```

### 5. Create Webhook

```bash
curl -X POST http://localhost:8000/api/v1/webhooks/ \
  -H "Authorization: Bearer eyJhbGc..." \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Order Webhook",
    "url": "https://example.com/webhooks/orders",
    "events": ["order.created", "order.updated"]
  }'
```

### 6. Check Subscription Features

```bash
curl -X GET "http://localhost:8000/api/v1/subscriptions/me/features/webhooks" \
  -H "Authorization: Bearer eyJhbGc..."
```

## Database Migrations

Create a new migration after modifying models:

```bash
alembic revision --autogenerate -m "Description of changes"
```

Apply migrations:

```bash
alembic upgrade head
```

## Key Concepts

### Tenant Isolation

- All queries are tenant-aware and filtered by tenant_id
- Users can only access data within their tenant
- The `TenantContext` middleware automatically injects tenant information from JWT tokens

### JWT Tokens

Tokens include tenant-specific claims:
```json
{
  "sub": "user_id",
  "tenant_id": "tenant_id",
  "email": "user@example.com",
  "exp": 1234567890,
  "iat": 1234567890
}
```

### Subscription Plans

Three default plans:
- **FREE**: 1 user, 1 project, 1000 API requests/day
- **PRO**: 5 users, 10 projects, 50k requests/day
- **ENTERPRISE**: 100 users, 100 projects, 1M requests/day

Add feature flags by modifying `PLAN_CONFIG` in `app/domains/billing/service.py`

## Security Considerations

1. Change `SECRET_KEY` in `.env` to a strong random value
2. Use HTTPS in production
3. Implement CORS properly for your frontend domains
4. Add request validation and sanitization
5. Use environment variables for sensitive data
6. Implement proper logging and monitoring
7. Add rate limiting per tenant ID instead of IP
8. Use password hashing (Bcrypt) for authentication

## Production Checklist

- [ ] Change SECRET_KEY in .env
- [ ] Set DEBUG=False
- [ ] Use PostgreSQL instead of SQLite
- [ ] Configure proper CORS origins
- [ ] Set up proper logging
- [ ] Implement monitoring and alerting
- [ ] Add database backups
- [ ] Use HTTPS
- [ ] Implement API versioning strategy
- [ ] Add comprehensive tests
- [ ] Set up CI/CD pipeline
- [ ] Use secrets management
- [ ] Implement audit logging
- [ ] Add request/response validation
- [ ] Set up proper error handling

## Contributing

Feel free to extend and customize this template for your specific needs:

1. Add more domains as needed
2. Implement custom business logic in domain services
3. Add additional endpoints
4. Extend models with more fields
5. Implement email notifications
6. Add payment integration
7. Add analytics and metrics
8. Implement advanced audit logging

## License

MIT License

## Support

For issues or questions, refer to FastAPI documentation: https://fastapi.tiangolo.com/
