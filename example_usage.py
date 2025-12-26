"""Example usage and testing the SaaS backend."""
import requests
import json
from typing import Optional

# Configuration
BASE_URL = "http://localhost:8000"
TENANT_SLUG = "acme-corp"

# Global token storage
auth_token = None


def print_response(response: requests.Response, title: str = ""):
    """Pretty print response."""
    print(f"\n{'='*60}")
    if title:
        print(f"  {title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")


def headers(with_auth: bool = False) -> dict:
    """Get request headers."""
    h = {"Content-Type": "application/json"}
    if with_auth and auth_token:
        h["Authorization"] = f"Bearer {auth_token}"
    return h


def example_create_tenant():
    """Example: Create a new tenant."""
    global auth_token
    
    data = {
        "name": "Acme Corporation",
        "slug": TENANT_SLUG,
        "description": "A great SaaS customer"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/tenants/",
        headers=headers(),
        json=data
    )
    
    print_response(response, "Create Tenant")
    return response.json() if response.status_code == 200 else None


def example_register_user(email: str, password: str, username: str):
    """Example: Register a new user."""
    global auth_token
    
    data = {
        "email": email,
        "password": password,
        "username": username
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/register?tenant_slug={TENANT_SLUG}",
        headers=headers(),
        json=data
    )
    
    print_response(response, f"Register User: {email}")
    
    if response.status_code == 200:
        result = response.json()
        auth_token = result["access_token"]
        return result
    
    return None


def example_login(email: str, password: str):
    """Example: Login user."""
    global auth_token
    
    data = {
        "email": email,
        "password": password
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/login?tenant_slug={TENANT_SLUG}",
        headers=headers(),
        json=data
    )
    
    print_response(response, f"Login User: {email}")
    
    if response.status_code == 200:
        result = response.json()
        auth_token = result["access_token"]
        return result
    
    return None


def example_get_current_user():
    """Example: Get current logged-in user."""
    response = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers(with_auth=True)
    )
    
    print_response(response, "Get Current User")
    return response.json() if response.status_code == 200 else None


def example_list_users():
    """Example: List all users in tenant."""
    response = requests.get(
        f"{BASE_URL}/api/v1/users/",
        headers=headers(with_auth=True)
    )
    
    print_response(response, "List Tenant Users")
    return response.json() if response.status_code == 200 else None


def example_create_user(email: str, password: str, username: str):
    """Example: Create user as admin."""
    data = {
        "email": email,
        "password": password,
        "username": username
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=headers(with_auth=True),
        json=data
    )
    
    print_response(response, f"Create User: {email}")
    return response.json() if response.status_code == 200 else None


def example_get_subscription():
    """Example: Get tenant subscription."""
    response = requests.get(
        f"{BASE_URL}/api/v1/subscriptions/me",
        headers=headers(with_auth=True)
    )
    
    print_response(response, "Get Tenant Subscription")
    return response.json() if response.status_code == 200 else None


def example_upgrade_subscription(new_plan: str):
    """Example: Upgrade subscription plan."""
    data = {"plan": new_plan}
    
    response = requests.put(
        f"{BASE_URL}/api/v1/subscriptions/me",
        headers=headers(with_auth=True),
        json=data
    )
    
    print_response(response, f"Upgrade to {new_plan.upper()} Plan")
    return response.json() if response.status_code == 200 else None


def example_check_feature(feature: str):
    """Example: Check if tenant has feature access."""
    response = requests.get(
        f"{BASE_URL}/api/v1/subscriptions/me/features/{feature}",
        headers=headers(with_auth=True)
    )
    
    print_response(response, f"Check Feature Access: {feature}")
    return response.json() if response.status_code == 200 else None


def example_get_plan_limits():
    """Example: Get subscription plan limits."""
    response = requests.get(
        f"{BASE_URL}/api/v1/subscriptions/me/limits",
        headers=headers(with_auth=True)
    )
    
    print_response(response, "Get Plan Limits")
    return response.json() if response.status_code == 200 else None


def example_create_webhook():
    """Example: Create webhook."""
    data = {
        "name": "Order Events Webhook",
        "url": "https://example.com/webhooks/orders",
        "events": ["order.created", "order.updated", "order.cancelled"]
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/webhooks/",
        headers=headers(with_auth=True),
        json=data
    )
    
    print_response(response, "Create Webhook")
    return response.json() if response.status_code == 200 else None


def example_list_webhooks():
    """Example: List all webhooks."""
    response = requests.get(
        f"{BASE_URL}/api/v1/webhooks/",
        headers=headers(with_auth=True)
    )
    
    print_response(response, "List Webhooks")
    return response.json() if response.status_code == 200 else None


def example_update_webhook(webhook_id: str):
    """Example: Update webhook."""
    data = {
        "name": "Updated Webhook",
        "events": ["order.created", "order.cancelled"]
    }
    
    response = requests.put(
        f"{BASE_URL}/api/v1/webhooks/{webhook_id}",
        headers=headers(with_auth=True),
        json=data
    )
    
    print_response(response, "Update Webhook")
    return response.json() if response.status_code == 200 else None


def example_get_tenant_info(tenant_id: str):
    """Example: Get tenant info."""
    response = requests.get(
        f"{BASE_URL}/api/v1/tenants/{tenant_id}",
        headers=headers(with_auth=True)
    )
    
    print_response(response, "Get Tenant Info")
    return response.json() if response.status_code == 200 else None


def run_full_example():
    """Run complete example flow."""
    print("\n" + "="*60)
    print("  SAAS BACKEND EXAMPLE - COMPLETE FLOW")
    print("="*60)
    
    # 1. Create tenant
    print("\n1️⃣  Creating tenant...")
    tenant = example_create_tenant()
    if not tenant:
        print("❌ Failed to create tenant")
        return
    
    tenant_id = tenant.get("id")
    print(f"✅ Tenant created: {tenant_id}")
    
    # 2. Register first user
    print("\n2️⃣  Registering first user...")
    user1 = example_register_user(
        "john@acme.com",
        "SecurePass123!",
        "John Doe"
    )
    if not user1:
        print("❌ Failed to register user")
        return
    print(f"✅ User registered: {user1.get('user_id')}")
    
    # 3. Get current user
    print("\n3️⃣  Getting current user...")
    current_user = example_get_current_user()
    print(f"✅ Current user: {current_user.get('email') if current_user else 'None'}")
    
    # 4. Get subscription
    print("\n4️⃣  Getting tenant subscription...")
    subscription = example_get_subscription()
    if subscription:
        print(f"✅ Plan: {subscription.get('plan')}")
        print(f"   Max Users: {subscription.get('max_users')}")
        print(f"   Max Projects: {subscription.get('max_projects')}")
        print(f"   Max API Requests: {subscription.get('max_api_requests')}")
    
    # 5. Check features
    print("\n5️⃣  Checking feature access...")
    basic_api = example_check_feature("basic_api")
    webhooks = example_check_feature("webhooks")
    if basic_api:
        print(f"✅ basic_api: {basic_api.get('has_access')}")
    if webhooks:
        print(f"✅ webhooks: {webhooks.get('has_access')}")
    
    # 6. Get plan limits
    print("\n6️⃣  Getting plan limits...")
    limits = example_get_plan_limits()
    if limits:
        print(f"✅ Plan limits: {limits}")
    
    # 7. Create webhook
    print("\n7️⃣  Creating webhook...")
    webhook = example_create_webhook()
    if not webhook:
        print("❌ Failed to create webhook")
    else:
        webhook_id = webhook.get("id")
        print(f"✅ Webhook created: {webhook_id}")
        
        # 8. Update webhook
        print("\n8️⃣  Updating webhook...")
        updated = example_update_webhook(webhook_id)
        print(f"✅ Webhook updated")
    
    # 9. Create another user
    print("\n9️⃣  Creating another user...")
    user2 = example_create_user(
        "jane@acme.com",
        "SecurePass456!",
        "Jane Smith"
    )
    print(f"✅ User created: {user2.get('id') if user2 else 'Failed'}")
    
    # 10. List users
    print("\n🔟 Listing all users in tenant...")
    users = example_list_users()
    if users:
        print(f"✅ Total users: {len(users)}")
        for user in users:
            print(f"   - {user.get('email')}")
    
    # 11. Upgrade subscription
    print("\n1️⃣1️⃣  Upgrading to PRO plan...")
    upgraded = example_upgrade_subscription("pro")
    if upgraded:
        print(f"✅ Upgraded to: {upgraded.get('plan')}")
        print(f"   New max users: {upgraded.get('max_users')}")
    
    # 12. Get tenant info
    print("\n1️⃣2️⃣  Getting tenant information...")
    tenant_info = example_get_tenant_info(tenant_id)
    if tenant_info:
        print(f"✅ Tenant: {tenant_info.get('name')}")
        print(f"   Slug: {tenant_info.get('slug')}")
    
    print("\n" + "="*60)
    print("  ✅ EXAMPLE COMPLETED SUCCESSFULLY")
    print("="*60)


if __name__ == "__main__":
    try:
        run_full_example()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to server")
        print("Make sure the server is running: uvicorn main:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
