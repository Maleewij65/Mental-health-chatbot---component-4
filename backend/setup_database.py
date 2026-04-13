"""
Database Setup Script
This script helps you set up the database and test the connection.
"""
import os
from dotenv import load_dotenv
import psycopg2
from psycopg2 import sql

def check_env_file():
    """Check if .env file exists"""
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if not os.path.exists(env_path):
        print("[X] .env file not found!")
        print("\n[!] Please create a .env file in the backend directory with:")
        print("""
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=mental_health_chatbot
DATABASE_USER=postgres
DATABASE_PASSWORD=your_password_here
""")
        return False
    print("[OK] .env file found")
    return True

def test_connection():
    """Test database connection"""
    try:
        load_dotenv()
        
        conn = psycopg2.connect(
            host=os.getenv('DATABASE_HOST'),
            port=os.getenv('DATABASE_PORT'),
            database=os.getenv('DATABASE_NAME'),
            user=os.getenv('DATABASE_USER'),
            password=os.getenv('DATABASE_PASSWORD')
        )
        
        print("[OK] Database connection successful!")
        
        # Check if database exists and is accessible
        cur = conn.cursor()
        cur.execute("SELECT version();")
        version = cur.fetchone()
        print(f"[INFO] PostgreSQL version: {version[0]}")
        
        cur.close()
        conn.close()
        return True
        
    except psycopg2.OperationalError as e:
        print(f"[X] Connection failed: {e}")
        print("\n[!] Troubleshooting tips:")
        print("1. Make sure PostgreSQL is running")
        print("2. Check your .env file credentials")
        print("3. Verify the database exists")
        print("4. Check if your PostgreSQL password is correct")
        return False
    except Exception as e:
        print(f"[X] Error: {e}")
        return False

def create_database():
    """Create the database if it doesn't exist"""
    try:
        load_dotenv()
        
        # Connect to default postgres database to create new database
        conn = psycopg2.connect(
            host=os.getenv('DATABASE_HOST'),
            port=os.getenv('DATABASE_PORT'),
            database='postgres',  # Connect to default database
            user=os.getenv('DATABASE_USER'),
            password=os.getenv('DATABASE_PASSWORD')
        )
        
        conn.autocommit = True
        cur = conn.cursor()
        
        # Check if database exists
        db_name = os.getenv('DATABASE_NAME')
        cur.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (db_name,)
        )
        exists = cur.fetchone()
        
        if exists:
            print(f"[OK] Database '{db_name}' already exists")
        else:
            # Create database
            cur.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier(db_name)
                )
            )
            print(f"[OK] Database '{db_name}' created successfully!")
        
        cur.close()
        conn.close()
        return True
        
    except psycopg2.OperationalError as e:
        print(f"[X] Failed to create database: {e}")
        return False
    except Exception as e:
        print(f"[X] Error: {e}")
        return False

def initialize_tables():
    """Initialize database tables"""
    try:
        from database import init_database
        print("\n[INFO] Initializing database tables...")
        init_database()
        print("[OK] Database tables initialized successfully!")
        return True
    except Exception as e:
        print(f"[X] Failed to initialize tables: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Mental Health Chatbot - Database Setup")
    print("=" * 50)
    print()
    
    # Step 1: Check .env file
    if not check_env_file():
        print("\n[!] Tip: Copy .env.template to .env and fill in your values")
        exit(1)
    
    print()
    
    # Step 2: Try to create database
    print("[INFO] Checking database...")
    create_database()
    
    print()
    
    # Step 3: Test connection
    print("[INFO] Testing database connection...")
    if test_connection():
        print()
        # Step 4: Initialize tables
        initialize_tables()
        print()
        print("=" * 50)
        print("[OK] Setup complete! You can now run the backend server.")
        print("=" * 50)
    else:
        print()
        print("=" * 50)
        print("[X] Setup incomplete. Please fix the errors above.")
        print("=" * 50)

