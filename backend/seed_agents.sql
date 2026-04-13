-- Seed dummy delivery agents
-- Passwords are hashed using bcrypt (pre-generated for: "Agent123")
-- You can regenerate these hashes using Python if needed

-- Agent 1: Alex Johnson (Bike)
INSERT INTO user_account (name, email, phone, password, role)
VALUES (
    'Alex Johnson',
    'agent1@courier.com',
    '555-0101',
    '$2b$12$QQQh2UDKNUCfABQc5n8YwONvhDRLT.XYuGqZlwcZZxnY7Q8y2HKBq', -- Agent123
    'DELIVERY_AGENT'
) ON CONFLICT (email) DO NOTHING;

-- Get the user_id and insert delivery_agent record for Agent 1
INSERT INTO delivery_agent (agent_id, role, availability_status, total_deliveries, rating)
SELECT user_id, 'BIKE', 'AVAILABLE', 0, 0.00
FROM user_account
WHERE email = 'agent1@courier.com'
AND NOT EXISTS (
    SELECT 1 FROM delivery_agent WHERE agent_id = (
        SELECT user_id FROM user_account WHERE email = 'agent1@courier.com'
    )
) LIMIT 1;

-- Insert bike details for Agent 1
INSERT INTO bike_agent (agent_id, bike_license_no, max_load_small)
SELECT user_id, 'DL-BIKE-2024-001', 50.0
FROM user_account
WHERE email = 'agent1@courier.com'
AND NOT EXISTS (
    SELECT 1 FROM bike_agent WHERE agent_id = (
        SELECT user_id FROM user_account WHERE email = 'agent1@courier.com'
    )
) LIMIT 1;

-- Agent 2: Maria Garcia (Truck)
INSERT INTO user_account (name, email, phone, password, role)
VALUES (
    'Maria Garcia',
    'agent2@courier.com',
    '555-0102',
    '$2b$12$QQQh2UDKNUCfABQc5n8YwONvhDRLT.XYuGqZlwcZZxnY7Q8y2HKBq', -- Agent123
    'DELIVERY_AGENT'
) ON CONFLICT (email) DO NOTHING;

INSERT INTO delivery_agent (agent_id, role, availability_status, total_deliveries, rating)
SELECT user_id, 'TRUCK', 'AVAILABLE', 0, 0.00
FROM user_account
WHERE email = 'agent2@courier.com'
AND NOT EXISTS (
    SELECT 1 FROM delivery_agent WHERE agent_id = (
        SELECT user_id FROM user_account WHERE email = 'agent2@courier.com'
    )
) LIMIT 1;

INSERT INTO truck_agent (agent_id, truck_license_no, heavy_capacity)
SELECT user_id, 'DL-TRUCK-2024-001', 15000.0
FROM user_account
WHERE email = 'agent2@courier.com'
AND NOT EXISTS (
    SELECT 1 FROM truck_agent WHERE agent_id = (
        SELECT user_id FROM user_account WHERE email = 'agent2@courier.com'
    )
) LIMIT 1;

-- Agent 3: Raj Patel (Bike)
INSERT INTO user_account (name, email, phone, password, role)
VALUES (
    'Raj Patel',
    'agent3@courier.com',
    '555-0103',
    '$2b$12$QQQh2UDKNUCfABQc5n8YwONvhDRLT.XYuGqZlwcZZxnY7Q8y2HKBq', -- Agent123
    'DELIVERY_AGENT'
) ON CONFLICT (email) DO NOTHING;

INSERT INTO delivery_agent (agent_id, role, availability_status, total_deliveries, rating)
SELECT user_id, 'BIKE', 'AVAILABLE', 0, 0.00
FROM user_account
WHERE email = 'agent3@courier.com'
AND NOT EXISTS (
    SELECT 1 FROM delivery_agent WHERE agent_id = (
        SELECT user_id FROM user_account WHERE email = 'agent3@courier.com'
    )
) LIMIT 1;

INSERT INTO bike_agent (agent_id, bike_license_no, max_load_small)
SELECT user_id, 'DL-BIKE-2024-002', 50.0
FROM user_account
WHERE email = 'agent3@courier.com'
AND NOT EXISTS (
    SELECT 1 FROM bike_agent WHERE agent_id = (
        SELECT user_id FROM user_account WHERE email = 'agent3@courier.com'
    )
) LIMIT 1;

-- Agent 4: Sarah Chen (Truck)
INSERT INTO user_account (name, email, phone, password, role)
VALUES (
    'Sarah Chen',
    'agent4@courier.com',
    '555-0104',
    '$2b$12$QQQh2UDKNUCfABQc5n8YwONvhDRLT.XYuGqZlwcZZxnY7Q8y2HKBq', -- Agent123
    'DELIVERY_AGENT'
) ON CONFLICT (email) DO NOTHING;

INSERT INTO delivery_agent (agent_id, role, availability_status, total_deliveries, rating)
SELECT user_id, 'TRUCK', 'AVAILABLE', 0, 0.00
FROM user_account
WHERE email = 'agent4@courier.com'
AND NOT EXISTS (
    SELECT 1 FROM delivery_agent WHERE agent_id = (
        SELECT user_id FROM user_account WHERE email = 'agent4@courier.com'
    )
) LIMIT 1;

INSERT INTO truck_agent (agent_id, truck_license_no, heavy_capacity)
SELECT user_id, 'DL-TRUCK-2024-002', 8000.0
FROM user_account
WHERE email = 'agent4@courier.com'
AND NOT EXISTS (
    SELECT 1 FROM truck_agent WHERE agent_id = (
        SELECT user_id FROM user_account WHERE email = 'agent4@courier.com'
    )
) LIMIT 1;

-- Confirmation query to show what was inserted
SELECT 
    ua.user_id,
    ua.name,
    ua.email,
    ua.phone,
    da.role as agent_type,
    da.availability_status
FROM user_account ua
LEFT JOIN delivery_agent da ON ua.user_id = da.agent_id
WHERE ua.email IN ('agent1@courier.com', 'agent2@courier.com', 'agent3@courier.com', 'agent4@courier.com')
ORDER BY ua.user_id;
