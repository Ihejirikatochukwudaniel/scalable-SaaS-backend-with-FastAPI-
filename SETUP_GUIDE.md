"""
SETUP AND INSTALLATION GUIDE
Complete step-by-step instructions to get the SaaS backend running
"""

# ==============================================================================
# INITIAL SETUP
# ==============================================================================

## Step 1: Verify Python Installation

```bash
python --version  # Should be 3.8 or higher
pip --version
```

## Step 2: Navigate to Project Directory

```bash
cd "Scalable SaaS Backend with Multi-Tenancy"
```

## Step 3: Create Virtual Environment

### Windows PowerShell
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Windows Command Prompt
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

### macOS/Linux
```bash
python3 -m venv venv
source venv/bin/activate
```

## Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 5: Set Up Environment Variables

```bash
# Copy example to .env
copy .env.example .env  # Windows
cp .env.example .env    # macOS/Linux

# Edit .env and change SECRET_KEY to a random value
# You can generate one with: python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Step 6: Initialize Database

```bash
python -c "from app.core.database import init_db; init_db()"
```

## Step 7: Start the Server

### Option A: Using Startup Script (Recommended)
```bash
python startup.py
```

### Option B: Direct Start
```bash
uvicorn main:app --reload
```

## Step 8: Access the Application

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **API Root**: http://localhost:8000


# ==============================================================================
# TESTING THE API
# ==============================================================================

### Test 1: Health Check
```bash
curl http://localhost:8000/health
```

### Test 2: Create a Tenant

```bash
curl -X POST http://localhost:8000/api/v1/tenants/ \
  -H "Content-Type: application/json" \
  -d "{\"name\": \"My Company\", \"slug\": \"mycompany\", \"description\": \"Test\"}"
```

Response:
```json
{
  "id": "uuid-here",
  "name": "My Company",
  "slug": "mycompany",
  "description": "Test",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### Test 3: Register User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register?tenant_slug=mycompany" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"user@mycompany.com\", \"username\": \"john\", \"password\": \"SecurePass123!\"}"
```

Response:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user_id": "user-uuid",
  "tenant_id": "tenant-uuid"
}
```

### Test 4: Access Protected Endpoint

```bash
# Replace TOKEN with the access_token from previous response
curl -X GET http://localhost:8000/api/v1/users/ \
  -H "Authorization: Bearer TOKEN"
```

### Test 5: Run Full Example Script

```bash
python example_usage.py
```


# ==============================================================================
# RUNNING TESTS
# ==============================================================================

### Install pytest (if not included)

```bash
pip install pytest
```

### Run All Tests

```bash
pytest test_app.py -v
```

### Run Specific Test

```bash
pytest test_app.py::test_create_tenant -v
```

### Run with Coverage

```bash
pip install pytest-cov
pytest test_app.py --cov=app --cov-report=html
```


# ==============================================================================
# DOCKER SETUP
# ==============================================================================

### Build Docker Image

```bash
docker build -t saas-backend .
```

### Run Docker Container

```bash
docker run -p 8000:8000 saas-backend
```

### Using Docker Compose

```bash
docker-compose up
```

### Stop Docker

```bash
# Ctrl+C in terminal
# Or in another terminal:
docker-compose down
```


# ==============================================================================
# TROUBLESHOOTING
# ==============================================================================

### Issue: Python not found

**Solution:**
```bash
# Windows
py --version
py -m pip install -r requirements.txt

# macOS/Linux with Python 3
python3 -m pip install -r requirements.txt
```

### Issue: Virtual environment not activating

**Solution:**
```bash
# Make sure you're in the correct directory
# Try with full path
C:\path\to\venv\Scripts\Activate.ps1

# Or use:
.\venv\Scripts\Activate.ps1  # Windows PowerShell
source venv/bin/activate      # macOS/Linux
```

### Issue: Port 8000 already in use

**Solution:**
```bash
# Use different port
uvicorn main:app --port 8001

# Or kill process using port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -i :8000
kill -9 <PID>
```

### Issue: "ModuleNotFoundError: No module named 'app'"

**Solution:**
```bash
# Make sure you're in the project root directory
# And virtual environment is activated
pip install -r requirements.txt
```

### Issue: Database errors

**Solution:**
```bash
# Reinitialize database
python -c "from app.core.database import init_db; init_db()"

# Or delete and recreate (development only)
rm saas.db  # macOS/Linux
del saas.db # Windows
python startup.py
```

### Issue: JWT token errors

**Solution:**
```bash
# Make sure token is in correct format
# Header: "Authorization: Bearer token_value"

# Make sure SECRET_KEY is set in .env
# Generate new one:
python -c "import secrets; print(secrets.token_urlsafe(32))"
```


# ==============================================================================
# DEVELOPMENT WORKFLOW
# ==============================================================================

### 1. Making Changes

After modifying code, the server auto-reloads (with --reload flag)

### 2. Database Schema Changes

```bash
# Create new model in app/models/__init__.py

# Create migration
alembic revision --autogenerate -m "Description"

# Apply migration
alembic upgrade head
```

### 3. Adding New Endpoints

1. Create routes in `app/api/` folder
2. Create service in `app/domains/` folder
3. Add schemas to `app/core/schemas.py`
4. Import router in `app/api/__init__.py`
5. Test with curl or Swagger UI

### 4. Debugging

```bash
# Enable debug mode in .env
DEBUG=True

# Add logging to see what's happening
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug("Debug message")
```


# ==============================================================================
# PRODUCTION DEPLOYMENT
# ==============================================================================

### 1. Security Checklist

- [ ] Change SECRET_KEY to a random value
- [ ] Set DEBUG=False
- [ ] Configure CORS origins
- [ ] Use HTTPS
- [ ] Change database to PostgreSQL
- [ ] Set up proper environment variables
- [ ] Enable logging and monitoring

### 2. Production Requirements

```bash
# Add production dependencies
pip install gunicorn psycopg2-binary
```

### 3. Run with Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

### 4. Database Migration to PostgreSQL

1. Install PostgreSQL
2. Create database
3. Update .env:
   ```
   DATABASE_URL=postgresql://user:password@localhost:5432/saas_db
   ```
4. Run migrations:
   ```bash
   alembic upgrade head
   ```

### 5. Environment Variables for Production

Create a .env file with:
```
DEBUG=False
DATABASE_URL=postgresql://user:password@host:5432/db
SECRET_KEY=your-very-secure-random-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=15
RATE_LIMIT_ENABLED=True
```


# ==============================================================================
# USEFUL COMMANDS
# ==============================================================================

### Project Setup
```bash
python startup.py              # One-command setup and start
python -m venv venv            # Create virtual environment
venv\Scripts\activate          # Activate (Windows)
source venv/bin/activate       # Activate (macOS/Linux)
pip install -r requirements.txt # Install dependencies
```

### Running the Server
```bash
uvicorn main:app --reload      # Dev server with auto-reload
python startup.py              # All-in-one startup
python main.py                 # Direct run
gunicorn -w 4 main:app         # Production server
```

### Database
```bash
python -c "from app.core.database import init_db; init_db()"  # Initialize
alembic revision --autogenerate -m "msg"  # Create migration
alembic upgrade head                       # Apply migrations
alembic downgrade -1                       # Rollback migration
```

### Testing
```bash
pytest test_app.py             # Run all tests
pytest test_app.py -v          # Verbose output
pytest test_app.py::test_name  # Run specific test
pytest --cov=app               # With coverage
```

### API Testing
```bash
curl http://localhost:8000/health              # Health check
python example_usage.py                        # Full example
```

### Docker
```bash
docker build -t saas-backend .                 # Build image
docker run -p 8000:8000 saas-backend           # Run container
docker-compose up                              # With compose
docker-compose down                            # Stop compose
```

### Utilities
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"  # Generate SECRET_KEY
pip list                       # List installed packages
pip freeze > requirements.txt  # Save dependencies
python -m pip cache purge      # Clear pip cache
```


# ==============================================================================
# NEXT STEPS
# ==============================================================================

1. ✅ Complete the setup above
2. ✅ Test the API using curl or Swagger UI
3. ✅ Read README.md for full documentation
4. ✅ Review PROJECT_STRUCTURE.md for architecture
5. ✅ Check example_usage.py for API examples
6. ✅ Customize models and services for your needs
7. ✅ Add more endpoints as needed
8. ✅ Implement payment integration
9. ✅ Add email notifications
10. ✅ Deploy to production


# ==============================================================================
# GETTING HELP
# ==============================================================================

### FastAPI Documentation
https://fastapi.tiangolo.com/

### SQLAlchemy Documentation
https://docs.sqlalchemy.org/

### Alembic Documentation
https://alembic.sqlalchemy.org/

### PyJWT Documentation
https://pyjwt.readthedocs.io/

### Python Documentation
https://docs.python.org/3/


# ==============================================================================
# QUICK REFERENCE
# ==============================================================================

**Default Credentials (for testing):**
- Tenant: Create your own with /api/v1/tenants/
- User: Register with /api/v1/auth/register?tenant_slug=YOUR_SLUG
- Password: Any string (bcrypt hashed)

**Default Database:** SQLite (saas.db)
**Default Port:** 8000
**Default Host:** localhost
**Token Expiry:** 30 minutes (configurable)

**API Base URL:** http://localhost:8000/api/v1
**Swagger UI:** http://localhost:8000/docs
**ReDoc:** http://localhost:8000/redoc

---

For detailed documentation, see README.md and PROJECT_STRUCTURE.md
