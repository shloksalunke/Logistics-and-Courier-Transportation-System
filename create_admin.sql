-- Create Admin User for ADBMS Courier Management System
-- Admin Email: admin@courier.com
-- Admin Password: Admin@12345 (Bcrypt Hash: $2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lm)

BEGIN;

-- Insert into USER_ACCOUNT table
INSERT INTO USER_ACCOUNT (name, email, password_hash, role, created_at)
VALUES (
    'System Administrator',
    'admin@courier.com',
    '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lm',
    'ADMIN',
    NOW()
) ON CONFLICT (email) DO NOTHING;

-- Get the admin user_id for insertion into ADMIN_USER
WITH admin_insert AS (
    SELECT user_id FROM USER_ACCOUNT WHERE email = 'admin@courier.com'
)
INSERT INTO ADMIN_USER (user_id, department, created_at)
SELECT user_id, 'Operations', NOW() FROM admin_insert
WHERE NOT EXISTS (
    SELECT 1 FROM ADMIN_USER au 
    WHERE au.user_id = (SELECT user_id FROM admin_insert)
);

COMMIT;

-- Verification Query
SELECT 
    ua.user_id, 
    ua.name, 
    ua.email, 
    ua.role, 
    au.department, 
    ua.created_at,
    'Admin Created Successfully' as status
FROM USER_ACCOUNT ua
LEFT JOIN ADMIN_USER au ON ua.user_id = au.user_id
WHERE ua.email = 'admin@courier.com';
