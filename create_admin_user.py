#!/usr/bin/env python3
"""
Admin User Creation Script for ADBMS Courier Management System
Creates an admin user with email: admin@courier.com and password: Admin@12345
"""

import psycopg2
import sys
from datetime import datetime

def create_admin():
    """Create admin user in the database"""
    
    # Database connection parameters
    db_config = {
        'host': 'localhost',
        'database': 'courier_management',
        'user': 'postgres',
        'password': 'postgres',  # Default PostgreSQL password
        'port': 5432
    }
    
    try:
        # Connect to database
        conn = psycopg2.connect(**db_config)
        cursor = conn.cursor()
        
        print("✓ Connected to database")
        
        # Admin credentials
        admin_name = 'System Administrator'
        admin_email = 'admin@courier.com'
        # Pre-hashed password hash for "Admin@12345"
        admin_password_hash = '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lm'
        admin_role = 'ADMIN'
        admin_department = 'Operations'
        
        print(f"📧 Admin Email: {admin_email}")
        print(f"🔐 Admin Password: Admin@12345")
        
        # Start transaction
        cursor.execute("BEGIN;")
        
        # Insert into USER_ACCOUNT
        insert_user_sql = """
        INSERT INTO USER_ACCOUNT (name, email, phone, password, role)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (email) DO NOTHING;
        """
        
        cursor.execute(insert_user_sql, (admin_name, admin_email, '+1-800-ADMIN', admin_password_hash, admin_role))
        print("✓ Inserted into USER_ACCOUNT")
        
        # Get user_id and insert into ADMIN_USER
        get_user_id_sql = "SELECT user_id FROM USER_ACCOUNT WHERE email = %s;"
        cursor.execute(get_user_id_sql, (admin_email,))
        result = cursor.fetchone()
        
        if result:
            user_id = result[0]
            print(f"✓ Found user_id: {user_id}")
            
            # Insert into ADMIN_USER - admin_id is FK to user_id
            insert_admin_sql = """
            INSERT INTO ADMIN_USER (admin_id, department)
            VALUES (%s, %s)
            ON CONFLICT (admin_id) DO NOTHING;
            """
            
            cursor.execute(insert_admin_sql, (user_id, admin_department))
            print("✓ Inserted into ADMIN_USER table")
            
            # Commit transaction
            cursor.execute("COMMIT;")
            print("✓ Transaction committed")
            
            # Verify admin was created
            verify_sql = """
            SELECT 
                ua.user_id, 
                ua.name, 
                ua.email, 
                ua.role, 
                au.department
            FROM USER_ACCOUNT ua
            LEFT JOIN ADMIN_USER au ON ua.user_id = au.admin_id
            WHERE ua.email = %s;
            """
            
            cursor.execute(verify_sql, (admin_email,))
            admin_record = cursor.fetchone()
            
            if admin_record:
                print("\n" + "="*60)
                print("✅ ADMIN USER CREATED SUCCESSFULLY")
                print("="*60)
                print(f"User ID: {admin_record[0]}")
                print(f"Name: {admin_record[1]}")
                print(f"Email: {admin_record[2]}")
                print(f"Role: {admin_record[3]}")
                print(f"Department: {admin_record[4]}")
                print("="*60)
                print("\n🎉 Admin account ready to use!")
                print(f"   Email: {admin_email}")
                print(f"   Password: Admin@12345")
                print("\n📝 Next Steps:")
                print("   1. Start the backend: uvicorn app.main:app --reload --port 8000")
                print("   2. Start the frontend: npm run dev")
                print("   3. Login with admin credentials")
                print("   4. Run automated tests: python automated_test.py")
                
                return True
            else:
                print("❌ Admin creation verification failed")
                return False
        else:
            print("❌ Could not retrieve admin user_id")
            return False
            
    except psycopg2.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == '__main__':
    success = create_admin()
    sys.exit(0 if success else 1)
