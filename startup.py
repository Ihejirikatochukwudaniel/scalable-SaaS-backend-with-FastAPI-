"""
Startup script for the SaaS backend application.
Run this to quickly set up and start the server.
"""
import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n{'='*60}")
    print(f"  {description}")
    print(f"{'='*60}")
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"❌ {description} failed")
        return False
    print(f"✅ {description} completed")
    return True


def main():
    """Main startup function."""
    print("\n" + "="*60)
    print("  SAAS BACKEND STARTUP")
    print("="*60)
    
    # Check if requirements are installed
    print("\n1️⃣  Checking dependencies...")
    try:
        import fastapi
        import sqlalchemy
        print("✅ Dependencies found")
    except ImportError:
        print("❌ Dependencies not installed")
        print("\n📦 Installing dependencies...")
        if not run_command(
            f"{sys.executable} -m pip install -r requirements.txt",
            "Install dependencies"
        ):
            return False
    
    # Initialize database
    print("\n2️⃣  Initializing database...")
    try:
        from app.core.database import init_db
        init_db()
        print("✅ Database initialized")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False
    
    # Create .env if it doesn't exist
    if not Path(".env").exists():
        print("\n3️⃣  Creating .env file...")
        with open(".env", "w") as f:
            with open(".env.example", "r") as example:
                f.write(example.read())
        print("✅ .env file created (please update with your values)")
    else:
        print("\n3️⃣  .env file already exists")
    
    # Start server
    print("\n4️⃣  Starting server...")
    print("\n" + "="*60)
    print("  🚀 SERVER STARTING")
    print("="*60)
    print("\n📍 API: http://localhost:8000")
    print("📍 Docs: http://localhost:8000/docs")
    print("📍 ReDoc: http://localhost:8000/redoc")
    print("\n⏹️  Press CTRL+C to stop the server\n")
    
    run_command(
        f"{sys.executable} -m uvicorn main:app --reload --host 0.0.0.0 --port 8000",
        "Start server"
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
