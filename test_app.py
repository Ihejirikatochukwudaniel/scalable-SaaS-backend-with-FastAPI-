"""
Unit tests for the SaaS backend.
Run with: pytest test_app.py -v
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base
from app.models import TenantModel, UserModel, SubscriptionModel
from app.domains.tenants import TenantService
from app.domains.users import UserService
from app.domains.billing import BillingService
from app.core.schemas import TenantCreate, UserCreate, SubscriptionCreate
from app.core.security import hash_password, verify_password, create_access_token, decode_token


# Test database setup
@pytest.fixture
def test_db():
    """Create a test database."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    yield db
    db.close()


# ============================================================================
# SECURITY TESTS
# ============================================================================

def test_hash_password():
    """Test password hashing."""
    password = "SecurePassword123!"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)


def test_verify_wrong_password():
    """Test password verification with wrong password."""
    password = "SecurePassword123!"
    hashed = hash_password(password)
    assert not verify_password("WrongPassword", hashed)


def test_create_access_token():
    """Test JWT token creation."""
    token = create_access_token(
        user_id="user123",
        tenant_id="tenant123",
        email="user@example.com"
    )
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_decode_valid_token():
    """Test JWT token decoding."""
    token = create_access_token(
        user_id="user123",
        tenant_id="tenant123",
        email="user@example.com"
    )
    decoded = decode_token(token)
    assert decoded is not None
    assert decoded.sub == "user123"
    assert decoded.tenant_id == "tenant123"
    assert decoded.email == "user@example.com"


def test_decode_invalid_token():
    """Test JWT token decoding with invalid token."""
    decoded = decode_token("invalid.token.here")
    assert decoded is None


# ============================================================================
# TENANT SERVICE TESTS
# ============================================================================

def test_create_tenant(test_db):
    """Test creating a tenant."""
    tenant_data = TenantCreate(
        name="Test Corp",
        slug="test-corp",
        description="A test company"
    )
    tenant = TenantService.create_tenant(test_db, tenant_data)
    assert tenant.id is not None
    assert tenant.name == "Test Corp"
    assert tenant.slug == "test-corp"
    assert tenant.is_active is True


def test_get_tenant_by_id(test_db):
    """Test retrieving tenant by ID."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    created = TenantService.create_tenant(test_db, tenant_data)
    
    retrieved = TenantService.get_tenant_by_id(test_db, created.id)
    assert retrieved is not None
    assert retrieved.id == created.id
    assert retrieved.name == "Test Corp"


def test_get_tenant_by_slug(test_db):
    """Test retrieving tenant by slug."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    created = TenantService.create_tenant(test_db, tenant_data)
    
    retrieved = TenantService.get_tenant_by_slug(test_db, "test-corp")
    assert retrieved is not None
    assert retrieved.slug == "test-corp"


def test_update_tenant(test_db):
    """Test updating a tenant."""
    from app.core.schemas import TenantUpdate
    
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    update_data = TenantUpdate(name="Updated Corp")
    updated = TenantService.update_tenant(test_db, tenant.id, update_data)
    assert updated.name == "Updated Corp"


def test_delete_tenant(test_db):
    """Test deleting a tenant."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    success = TenantService.delete_tenant(test_db, tenant.id)
    assert success is True
    
    # Verify soft delete
    retrieved = TenantService.get_tenant_by_id(test_db, tenant.id)
    assert retrieved.is_active is False


# ============================================================================
# USER SERVICE TESTS
# ============================================================================

def test_create_user(test_db):
    """Test creating a user."""
    # Create tenant first
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    # Create user
    user_data = UserCreate(
        email="user@example.com",
        username="testuser",
        password="SecurePass123!"
    )
    user = UserService.create_user(test_db, tenant.id, user_data)
    assert user.id is not None
    assert user.email == "user@example.com"
    assert user.tenant_id == tenant.id


def test_get_user_by_email(test_db):
    """Test retrieving user by email."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    user_data = UserCreate(
        email="user@example.com",
        username="testuser",
        password="SecurePass123!"
    )
    created = UserService.create_user(test_db, tenant.id, user_data)
    
    retrieved = UserService.get_user_by_email(test_db, "user@example.com", tenant.id)
    assert retrieved is not None
    assert retrieved.email == "user@example.com"


def test_authenticate_user(test_db):
    """Test user authentication."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    user_data = UserCreate(
        email="user@example.com",
        username="testuser",
        password="SecurePass123!"
    )
    UserService.create_user(test_db, tenant.id, user_data)
    
    # Test successful authentication
    auth_user = UserService.authenticate_user(
        test_db, "user@example.com", "SecurePass123!", tenant.id
    )
    assert auth_user is not None
    
    # Test failed authentication
    auth_user = UserService.authenticate_user(
        test_db, "user@example.com", "WrongPassword", tenant.id
    )
    assert auth_user is None


def test_update_user(test_db):
    """Test updating a user."""
    from app.core.schemas import UserUpdate
    
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    user_data = UserCreate(
        email="user@example.com",
        username="testuser",
        password="SecurePass123!"
    )
    user = UserService.create_user(test_db, tenant.id, user_data)
    
    update_data = UserUpdate(username="updateduser")
    updated = UserService.update_user(test_db, user.id, tenant.id, update_data)
    assert updated.username == "updateduser"


# ============================================================================
# BILLING SERVICE TESTS
# ============================================================================

def test_create_subscription(test_db):
    """Test creating a subscription."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    sub_data = SubscriptionCreate(plan="free")
    subscription = BillingService.create_subscription(test_db, tenant.id, sub_data)
    assert subscription.tenant_id == tenant.id
    assert subscription.plan == "free"


def test_get_subscription(test_db):
    """Test retrieving a subscription."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    sub_data = SubscriptionCreate(plan="free")
    created = BillingService.create_subscription(test_db, tenant.id, sub_data)
    
    retrieved = BillingService.get_subscription(test_db, tenant.id)
    assert retrieved is not None
    assert retrieved.plan == "free"


def test_upgrade_plan(test_db):
    """Test upgrading subscription plan."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    sub_data = SubscriptionCreate(plan="free")
    BillingService.create_subscription(test_db, tenant.id, sub_data)
    
    upgraded = BillingService.upgrade_plan(test_db, tenant.id, "pro")
    assert upgraded.plan == "pro"
    assert upgraded.max_users == 5  # Pro plan has 5 users


def test_check_feature_access(test_db):
    """Test checking feature access."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    sub_data = SubscriptionCreate(plan="free")
    BillingService.create_subscription(test_db, tenant.id, sub_data)
    
    # Free plan has basic_api
    assert BillingService.check_feature_access(test_db, tenant.id, "basic_api") is True
    # Free plan doesn't have webhooks
    assert BillingService.check_feature_access(test_db, tenant.id, "webhooks") is False


def test_get_plan_limits(test_db):
    """Test getting plan limits."""
    tenant_data = TenantCreate(name="Test Corp", slug="test-corp")
    tenant = TenantService.create_tenant(test_db, tenant_data)
    
    sub_data = SubscriptionCreate(plan="pro")
    BillingService.create_subscription(test_db, tenant.id, sub_data)
    
    limits = BillingService.get_plan_limits(test_db, tenant.id)
    assert limits is not None
    assert limits["plan"] == "pro"
    assert limits["max_users"] == 5


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_full_tenant_workflow(test_db):
    """Test a complete tenant workflow."""
    # 1. Create tenant
    tenant_data = TenantCreate(
        name="Acme Corp",
        slug="acme",
        description="Test company"
    )
    tenant = TenantService.create_tenant(test_db, tenant_data)
    assert tenant.id is not None
    
    # 2. Create subscription
    sub_data = SubscriptionCreate(plan="pro")
    subscription = BillingService.create_subscription(test_db, tenant.id, sub_data)
    assert subscription.plan == "pro"
    
    # 3. Create users
    user_data1 = UserCreate(
        email="john@acme.com",
        username="john",
        password="Pass123!"
    )
    user1 = UserService.create_user(test_db, tenant.id, user_data1)
    
    user_data2 = UserCreate(
        email="jane@acme.com",
        username="jane",
        password="Pass456!"
    )
    user2 = UserService.create_user(test_db, tenant.id, user_data2)
    
    # 4. Verify tenant has 2 users
    users = UserService.get_tenant_users(test_db, tenant.id)
    assert len(users) == 2
    
    # 5. Authenticate a user
    auth_user = UserService.authenticate_user(
        test_db, "john@acme.com", "Pass123!", tenant.id
    )
    assert auth_user is not None
    
    # 6. Create JWT token
    token = create_access_token(
        user_id=auth_user.id,
        tenant_id=tenant.id,
        email=auth_user.email
    )
    assert token is not None
    
    # 7. Decode token
    decoded = decode_token(token)
    assert decoded.tenant_id == tenant.id
    assert decoded.sub == auth_user.id


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
