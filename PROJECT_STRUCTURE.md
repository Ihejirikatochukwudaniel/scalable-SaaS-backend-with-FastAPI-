"""
Complete Project Structure and Architecture Overview
"""

# PROJECT STRUCTURE

Scalable SaaS Backend with Multi-Tenancy/
│
├── 📂 app/                          # Main application package
│   ├── __init__.py
│   │
│   ├── 📂 api/                      # REST API endpoints
│   │   ├── __init__.py              # Router aggregation
│   │   ├── auth.py                  # Login & register (JWT)
│   │   ├── tenants.py               # Tenant CRUD
│   │   ├── users.py                 # User management
│   │   ├── subscriptions.py          # Billing & plans
│   │   ├── webhooks.py              # Webhook management
│   │   └── health.py                # Health checks
│   │
│   ├── 📂 core/                     # Core application logic
│   │   ├── __init__.py
│   │   ├── config.py                # Settings & environment
│   │   ├── database.py              # SQLAlchemy setup
│   │   ├── schemas.py               # Pydantic models
│   │   └── security.py              # JWT & password hashing
│   │
│   ├── 📂 domains/                  # Domain-driven modules
│   │   ├── 📂 users/
│   │   │   ├── __init__.py
│   │   │   └── service.py           # User business logic
│   │   ├── 📂 tenants/
│   │   │   ├── __init__.py
│   │   │   └── service.py           # Tenant business logic
│   │   ├── 📂 billing/
│   │   │   ├── __init__.py
│   │   │   └── service.py           # Subscription plans & limits
│   │   └── 📂 webhooks/
│   │       ├── __init__.py
│   │       └── service.py           # Webhook event handling
│   │
│   ├── 📂 middleware/               # HTTP middleware
│   │   ├── __init__.py              # TenantInjectionMiddleware
│   │   └── tenant_context.py        # Tenant context extraction
│   │
│   ├── 📂 models/                   # SQLAlchemy models
│   │   └── __init__.py              # All database models
│   │
│   └── 📂 utils/                    # Utility functions
│       ├── __init__.py
│       ├── helpers.py               # Helper functions
│       └── rate_limit.py            # Rate limiting (SlowAPI)
│
├── 📂 migrations/                   # Alembic database migrations
│   ├── env.py                       # Migration config
│   ├── script.py.mako               # Migration template
│   ├── __init__.py
│   └── 📂 versions/                 # Auto-generated migrations
│       └── __init__.py
│
├── 📜 main.py                       # FastAPI app factory
├── 📜 startup.py                    # Quick start script
├── 📜 example_usage.py              # Usage examples & testing
│
├── 📄 requirements.txt              # Python dependencies
├── 📄 .env.example                  # Environment template
├── 📄 .gitignore                    # Git ignore rules
│
├── 📦 Dockerfile                    # Docker image
├── 📦 docker-compose.yml            # Docker compose setup
│
├── 📋 alembic.ini                   # Alembic configuration
├── 📖 README.md                     # Full documentation
└── 📖 QUICKSTART.md                 # Quick start guide


# DATABASE SCHEMA

┌─────────────────────────────────────────────────────────────┐
│                         tenants                             │
├─────────────────────────────────────────────────────────────┤
│ id (PK, UUID)          │ Primary identifier                │
│ name (UNIQUE)          │ Organization name                 │
│ slug (UNIQUE, INDEX)   │ URL-friendly identifier           │
│ description            │ Organization description          │
│ is_active (INDEX)      │ Soft delete flag                  │
│ created_at             │ Creation timestamp                │
│ updated_at             │ Last update timestamp             │
└─────────────────────────────────────────────────────────────┘
         │
         │ 1:N relationship
         ▼
┌─────────────────────────────────────────────────────────────┐
│                         users                               │
├─────────────────────────────────────────────────────────────┤
│ id (PK, UUID)          │ Primary identifier                │
│ tenant_id (FK, INDEX)  │ References tenants.id             │
│ email (INDEX)          │ User email                        │
│ username               │ Display name                      │
│ hashed_password        │ Bcrypt hashed password            │
│ is_active (INDEX)      │ Account status                    │
│ is_superuser           │ Admin flag                        │
│ created_at             │ Creation timestamp                │
│ updated_at             │ Last update timestamp             │
└─────────────────────────────────────────────────────────────┘

         │
         │ 1:1 relationship
         ▼
┌─────────────────────────────────────────────────────────────┐
│                   subscriptions                             │
├─────────────────────────────────────────────────────────────┤
│ id (PK, UUID)          │ Primary identifier                │
│ tenant_id (FK, UNIQUE) │ References tenants.id             │
│ plan (INDEX)           │ FREE | PRO | ENTERPRISE           │
│ is_active              │ Subscription status               │
│ price_per_month        │ Monthly cost                      │
│ max_users              │ User limit                        │
│ max_projects           │ Project limit                     │
│ max_api_requests       │ Daily API limit                   │
│ features               │ JSON array of features            │
│ created_at             │ Creation timestamp                │
│ updated_at             │ Last update timestamp             │
└─────────────────────────────────────────────────────────────┘

         │
         │ 1:N relationship
         ▼
┌─────────────────────────────────────────────────────────────┐
│                       webhooks                              │
├─────────────────────────────────────────────────────────────┤
│ id (PK, UUID)          │ Primary identifier                │
│ tenant_id (FK, INDEX)  │ References tenants.id             │
│ name                   │ Webhook name                      │
│ url                    │ Callback URL                      │
│ secret                 │ HMAC signing secret               │
│ events                 │ JSON array of event types         │
│ is_active              │ Enabled/disabled flag             │
│ created_at             │ Creation timestamp                │
│ updated_at             │ Last update timestamp             │
└─────────────────────────────────────────────────────────────┘

         │
         │ N:N relationship (audit trail)
         ▼
┌─────────────────────────────────────────────────────────────┐
│                     audit_logs                              │
├─────────────────────────────────────────────────────────────┤
│ id (PK, UUID)          │ Primary identifier                │
│ tenant_id (FK, INDEX)  │ References tenants.id             │
│ user_id (FK)           │ References users.id               │
│ action                 │ create | update | delete          │
│ resource_type          │ user | tenant | subscription      │
│ resource_id            │ ID of changed resource            │
│ changes                │ JSON diff of changes              │
│ created_at (INDEX)     │ Action timestamp                  │
└─────────────────────────────────────────────────────────────┘


# API ENDPOINTS

Authentication (No Auth Required)
├── POST   /api/v1/auth/login         - Login user → JWT token
└── POST   /api/v1/auth/register      - Register new user

Tenants (Auth Required)
├── POST   /api/v1/tenants/           - Create tenant
├── GET    /api/v1/tenants/{id}       - Get tenant details
├── PUT    /api/v1/tenants/{id}       - Update tenant
└── DELETE /api/v1/tenants/{id}       - Delete (soft) tenant

Users (Auth Required)
├── POST   /api/v1/users/             - Create user in tenant
├── GET    /api/v1/users/             - List tenant users
├── GET    /api/v1/users/me           - Get current user
├── GET    /api/v1/users/{id}         - Get user by ID
├── PUT    /api/v1/users/{id}         - Update user
└── DELETE /api/v1/users/{id}         - Delete (soft) user

Subscriptions (Auth Required)
├── GET    /api/v1/subscriptions/me   - Get current subscription
├── PUT    /api/v1/subscriptions/me   - Upgrade plan
├── GET    /api/v1/subscriptions/me/features/{feature}  - Check feature
└── GET    /api/v1/subscriptions/me/limits   - Get plan limits

Webhooks (Auth Required)
├── POST   /api/v1/webhooks/          - Create webhook
├── GET    /api/v1/webhooks/          - List webhooks
├── GET    /api/v1/webhooks/{id}      - Get webhook details
├── PUT    /api/v1/webhooks/{id}      - Update webhook
├── DELETE /api/v1/webhooks/{id}      - Delete webhook
└── POST   /api/v1/webhooks/{id}/regenerate-secret  - New secret

Health (No Auth Required)
├── GET    /health                    - Health check
└── GET    /                          - API info


# AUTHENTICATION FLOW

1. User Registration/Login
   ├─ POST /auth/register or /auth/login
   ├─ Tenant identified by slug parameter
   └─ Returns JWT token

2. JWT Token Structure
   {
     "sub": "user_id",              # Token subject (user ID)
     "tenant_id": "tenant_id",      # Tenant identifier
     "email": "user@example.com",   # User email
     "exp": 1234567890,             # Expiration time
     "iat": 1234567890              # Issued at time
   }

3. Protected Request
   ├─ Include header: "Authorization: Bearer token"
   ├─ Middleware extracts tenant_id from token
   ├─ TenantContext set in request state
   └─ All DB queries filtered by tenant_id

4. Tenant Isolation
   ├─ Users can only query their own tenant's data
   ├─ Database queries automatically filtered
   ├─ Foreign key constraints enforce isolation
   └─ Middleware validates tenant ownership


# KEY FEATURES

✅ Multi-Tenancy
   - Complete data isolation per tenant
   - Tenant-aware database queries
   - Foreign key constraints

✅ Authentication & Authorization
   - JWT-based authentication
   - Tenant-specific claims
   - Password hashing with bcrypt
   - Token expiration

✅ Subscription Plans
   - Three tiers: FREE, PRO, ENTERPRISE
   - Feature flags per plan
   - Usage limits (users, projects, API requests)
   - Plan upgrade capability

✅ Rate Limiting
   - Per-IP rate limiting with SlowAPI
   - Configurable requests per time period
   - Graceful error handling

✅ Webhooks
   - Event-based integrations
   - Secret key generation
   - Event filtering per webhook
   - Per-tenant isolation

✅ Domain-Driven Design
   - Separated concerns by domain
   - Service layer for business logic
   - Clean architecture

✅ Database
   - SQLite for development (fast setup)
   - SQLAlchemy ORM (database agnostic)
   - Alembic migrations (version control)
   - Proper indexing and constraints

✅ Production-Ready
   - Comprehensive error handling
   - Request validation with Pydantic
   - Logging and monitoring hooks
   - Docker support
   - Environment configuration


# CONFIGURATION

Development (.env)
├─ DEBUG=True
├─ DATABASE_URL=sqlite:///./saas.db
├─ SECRET_KEY=dev-key (CHANGE THIS!)
└─ ACCESS_TOKEN_EXPIRE_MINUTES=30

Production (.env)
├─ DEBUG=False
├─ DATABASE_URL=postgresql://...
├─ SECRET_KEY=secure-random-key (MUST CHANGE!)
├─ ACCESS_TOKEN_EXPIRE_MINUTES=15
└─ CORS origins restricted


# DEPENDENCIES

Core Framework
├── FastAPI          # Web framework
├── Uvicorn          # ASGI server
└── Pydantic         # Data validation

Database
├── SQLAlchemy       # ORM
└── Alembic          # Migrations

Security
├── python-jose      # JWT handling
├── PyJWT            # Token management
└── passlib          # Password hashing

Additional
├── slowapi          # Rate limiting
├── python-multipart # Form parsing
└── httpx            # HTTP client

Development
├── uvicorn[standard]  # With reload support
└── Full versions in requirements.txt


# DESIGN PATTERNS

1. Service Layer Pattern
   - Business logic in domain services
   - Decoupled from API endpoints
   - Easy to test and reuse

2. Dependency Injection
   - FastAPI Depends() for services
   - Database session injection
   - Middleware-based context

3. Tenant Context Pattern
   - Extract tenant from JWT
   - Store in request state
   - Available to all handlers

4. Repository Pattern (Simplified)
   - Services handle database queries
   - All queries tenant-filtered
   - Consistent query patterns

5. DTO Pattern
   - Pydantic schemas for validation
   - Separate request/response models
   - Type safety

6. Middleware Pattern
   - Automatic tenant extraction
   - Request/response logging
   - Error handling


# SECURITY CONSIDERATIONS

🔐 In Production:

1. Change SECRET_KEY to random value
2. Use HTTPS only (redirect HTTP to HTTPS)
3. Use PostgreSQL instead of SQLite
4. Implement HTTPS certificate management
5. Add request rate limiting per tenant
6. Enable CORS only for specific domains
7. Use environment variables for secrets
8. Implement audit logging
9. Add input sanitization
10. Use database connection pooling
11. Implement backup strategy
12. Set up monitoring/alerting
13. Use secrets management (Vault, AWS Secrets)
14. Implement security headers
15. Add CSRF protection if needed
16. Regular security audits
17. Keep dependencies updated
18. Use VPN for database access
19. Implement database encryption
20. Add request signing/validation


# SCALING CONSIDERATIONS

1. Database
   - Switch from SQLite to PostgreSQL
   - Use read replicas
   - Implement connection pooling
   - Add database indexing strategy

2. Caching
   - Add Redis for session caching
   - Cache subscription plans
   - Cache webhook subscriptions

3. Background Jobs
   - Use Celery for async tasks
   - Send webhooks asynchronously
   - Process audit logs

4. Horizontal Scaling
   - Stateless API servers
   - Load balancer
   - Separate database

5. API Gateway
   - API versioning
   - Request throttling
   - Authentication gateway

6. Monitoring
   - Application performance
   - Database metrics
   - Error tracking
   - User analytics


# TESTING

Unit Tests
├── Test domain services
├── Test schemas
└── Test security functions

Integration Tests
├── Test API endpoints
├── Test database operations
└── Test authentication flow

Load Tests
├── Test rate limiting
├── Test concurrent requests
└── Test database performance


# DEPLOYMENT

Local Development
├── Python venv
├── SQLite database
├── Uvicorn server
└── Auto-reload enabled

Docker Deployment
├── Build image from Dockerfile
├── Run with docker-compose
├── Volume mounts for database
└── Environment variables in .env

Production Deployment
├── Kubernetes or Docker Swarm
├── PostgreSQL database
├── Gunicorn + Uvicorn
├── SSL/TLS certificates
├── Reverse proxy (Nginx)
├── Monitoring and logging
└── Backup strategy


---

This is a complete, production-ready FastAPI backend for SaaS applications
with multi-tenancy support. Customize and extend as needed for your use case.
