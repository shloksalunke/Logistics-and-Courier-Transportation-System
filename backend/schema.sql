-- ============================================================================
-- COURIER MANAGEMENT SYSTEM — PostgreSQL 18 Compatible Schema
-- EER-Compliant | ADBMS Mini Project
-- ============================================================================

-- ============================================================================
-- SECTION 0: CLEANUP (Drop in reverse dependency order)
-- ============================================================================

DROP TABLE IF EXISTS SHIPMENT_ARCHIVE   CASCADE;
DROP TABLE IF EXISTS AUDIT_LOG          CASCADE;
DROP TABLE IF EXISTS TRANSPORT          CASCADE;
DROP TABLE IF EXISTS SHIPMENT_WAREHOUSE CASCADE;
DROP TABLE IF EXISTS DELIVERY_ASSIGNMENT CASCADE;
DROP TABLE IF EXISTS TRACKING           CASCADE;
DROP TABLE IF EXISTS PAYMENT            CASCADE;
DROP TABLE IF EXISTS PACKAGE            CASCADE;
DROP TABLE IF EXISTS SHIPMENT           CASCADE;
DROP TABLE IF EXISTS ROUTE              CASCADE;
DROP TABLE IF EXISTS VEHICLE            CASCADE;
DROP TABLE IF EXISTS WAREHOUSE          CASCADE;
DROP TABLE IF EXISTS BIKE_AGENT         CASCADE;
DROP TABLE IF EXISTS TRUCK_AGENT        CASCADE;
DROP TABLE IF EXISTS DELIVERY_AGENT     CASCADE;
DROP TABLE IF EXISTS ADMIN_USER         CASCADE;
DROP TABLE IF EXISTS CUSTOMER           CASCADE;
DROP TABLE IF EXISTS USER_ACCOUNT       CASCADE;

-- Drop custom types if re-running
DROP TYPE IF EXISTS user_role           CASCADE;
DROP TYPE IF EXISTS agent_role          CASCADE;
DROP TYPE IF EXISTS agent_availability  CASCADE;
DROP TYPE IF EXISTS shipment_status     CASCADE;
DROP TYPE IF EXISTS tracking_status     CASCADE;
DROP TYPE IF EXISTS vehicle_type        CASCADE;
DROP TYPE IF EXISTS vehicle_status      CASCADE;
DROP TYPE IF EXISTS payment_mode        CASCADE;
DROP TYPE IF EXISTS payment_status      CASCADE;
DROP TYPE IF EXISTS payer_type          CASCADE;
DROP TYPE IF EXISTS assignment_status   CASCADE;
DROP TYPE IF EXISTS transport_status    CASCADE;

-- ============================================================================
-- SECTION 1: CUSTOM ENUM TYPES (PostgreSQL uses CREATE TYPE for enums)
-- ============================================================================

CREATE TYPE user_role          AS ENUM ('CUSTOMER', 'ADMIN', 'DELIVERY_AGENT');
CREATE TYPE agent_role         AS ENUM ('BIKE_AGENT', 'TRUCK_AGENT', 'GENERAL');
CREATE TYPE agent_availability AS ENUM ('AVAILABLE', 'BUSY', 'OFF_DUTY');
CREATE TYPE shipment_status    AS ENUM ('PENDING', 'IN_TRANSIT', 'DELIVERED', 'CANCELLED');
CREATE TYPE tracking_status    AS ENUM ('PENDING', 'IN_TRANSIT', 'DELIVERED', 'FAILED');
CREATE TYPE vehicle_type       AS ENUM ('BIKE', 'TRUCK', 'VAN', 'CAR');
CREATE TYPE vehicle_status     AS ENUM ('ACTIVE', 'INACTIVE', 'MAINTENANCE');
CREATE TYPE payment_mode       AS ENUM ('CARD', 'CASH', 'CHEQUE', 'ONLINE_TRANSFER', 'WALLET');
CREATE TYPE payment_status     AS ENUM ('PENDING', 'COMPLETED', 'FAILED', 'REFUNDED');
CREATE TYPE payer_type         AS ENUM ('CUSTOMER', 'ADMIN');
CREATE TYPE assignment_status  AS ENUM ('ASSIGNED', 'IN_PROGRESS', 'COMPLETED', 'FAILED');
CREATE TYPE transport_status   AS ENUM ('SCHEDULED', 'IN_TRANSIT', 'COMPLETED', 'CANCELLED');

-- ============================================================================
-- SECTION 2: CORE TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- EER SUPERTYPE: USER_ACCOUNT
-- Generalization → CUSTOMER, ADMIN, DELIVERY_AGENT
-- Disjoint constraint via 'role' column
-- ----------------------------------------------------------------------------
CREATE TABLE USER_ACCOUNT (
    user_id     SERIAL          PRIMARY KEY,
    name        VARCHAR(100)    NOT NULL,
    email       VARCHAR(100)    NOT NULL UNIQUE,
    phone       VARCHAR(15)     NOT NULL,
    password    VARCHAR(255)    NOT NULL,
    role        user_role       NOT NULL,
    created_at  TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- EER SUBTYPE: CUSTOMER  (PK = FK)
-- ----------------------------------------------------------------------------
CREATE TABLE CUSTOMER (
    customer_id      INT         PRIMARY KEY,
    address          VARCHAR(255),
    city             VARCHAR(50),
    total_shipments  INT         DEFAULT 0,
    CONSTRAINT fk_customer_user
        FOREIGN KEY (customer_id) REFERENCES USER_ACCOUNT(user_id)
        ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- EER SUBTYPE: ADMIN  (PK = FK)
-- (Renamed to ADMIN_USER to avoid conflict with PostgreSQL reserved word ADMIN)
-- ----------------------------------------------------------------------------
CREATE TABLE ADMIN_USER (
    admin_id    INT         PRIMARY KEY,
    department  VARCHAR(100),
    CONSTRAINT fk_admin_user
        FOREIGN KEY (admin_id) REFERENCES USER_ACCOUNT(user_id)
        ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- EER SUBTYPE: DELIVERY_AGENT  (PK = FK)
-- ----------------------------------------------------------------------------
CREATE TABLE DELIVERY_AGENT (
    agent_id              INT                 PRIMARY KEY,
    role                  agent_role          NOT NULL,
    availability_status   agent_availability  DEFAULT 'AVAILABLE',
    total_deliveries      INT                 DEFAULT 0,
    rating                NUMERIC(3,2)        DEFAULT 0.00,
    CONSTRAINT fk_agent_user
        FOREIGN KEY (agent_id) REFERENCES USER_ACCOUNT(user_id)
        ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- EER SUB-SUBTYPE: BIKE_AGENT
-- ----------------------------------------------------------------------------
CREATE TABLE BIKE_AGENT (
    agent_id         INT         PRIMARY KEY,
    bike_license_no  VARCHAR(50) NOT NULL,
    max_load_small   NUMERIC(5,2),
    CONSTRAINT fk_bike_agent
        FOREIGN KEY (agent_id) REFERENCES DELIVERY_AGENT(agent_id)
        ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- EER SUB-SUBTYPE: TRUCK_AGENT
-- ----------------------------------------------------------------------------
CREATE TABLE TRUCK_AGENT (
    agent_id          INT         PRIMARY KEY,
    truck_license_no  VARCHAR(50) NOT NULL,
    heavy_capacity    NUMERIC(8,2),
    CONSTRAINT fk_truck_agent
        FOREIGN KEY (agent_id) REFERENCES DELIVERY_AGENT(agent_id)
        ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- WAREHOUSE
-- ----------------------------------------------------------------------------
CREATE TABLE WAREHOUSE (
    warehouse_id  SERIAL       PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    city          VARCHAR(50)  NOT NULL,
    address       VARCHAR(255),
    capacity      INT          DEFAULT 0
);

-- ----------------------------------------------------------------------------
-- VEHICLE
-- ----------------------------------------------------------------------------
CREATE TABLE VEHICLE (
    vehicle_id       SERIAL          PRIMARY KEY,
    registration_no  VARCHAR(20)     NOT NULL UNIQUE,
    type             vehicle_type    NOT NULL,
    capacity         NUMERIC(8,2),
    status           vehicle_status  DEFAULT 'ACTIVE'
);

-- ----------------------------------------------------------------------------
-- ROUTE
-- ----------------------------------------------------------------------------
CREATE TABLE ROUTE (
    route_id     SERIAL       PRIMARY KEY,
    origin       VARCHAR(100) NOT NULL,
    destination  VARCHAR(100) NOT NULL,
    distance_km  NUMERIC(8,2)
);

-- ----------------------------------------------------------------------------
-- SHIPMENT (Strong entity)
-- ----------------------------------------------------------------------------
CREATE TABLE SHIPMENT (
    shipment_id       SERIAL           PRIMARY KEY,
    customer_id       INT              NOT NULL,
    receiver_name     VARCHAR(100)     NOT NULL,
    destination_city  VARCHAR(50)      NOT NULL,
    booking_date      TIMESTAMP        DEFAULT CURRENT_TIMESTAMP,
    delivery_date     TIMESTAMP,
    status            shipment_status  DEFAULT 'PENDING',
    CONSTRAINT fk_shipment_customer
        FOREIGN KEY (customer_id) REFERENCES CUSTOMER(customer_id)
        ON DELETE RESTRICT
);

-- ----------------------------------------------------------------------------
-- EER WEAK ENTITY: PACKAGE
-- Composite PK (shipment_id, package_id)
-- ----------------------------------------------------------------------------
CREATE TABLE PACKAGE (
    shipment_id   INT           NOT NULL,
    package_id    SERIAL        NOT NULL,
    weight        NUMERIC(10,3) NOT NULL,
    dimensions    VARCHAR(100),
    fragile_flag  BOOLEAN       DEFAULT FALSE,
    PRIMARY KEY (shipment_id, package_id),
    CONSTRAINT fk_package_shipment
        FOREIGN KEY (shipment_id) REFERENCES SHIPMENT(shipment_id)
        ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- TRACKING  (State renamed → status)
-- ----------------------------------------------------------------------------
CREATE TABLE TRACKING (
    tracking_id   SERIAL           PRIMARY KEY,
    shipment_id   INT              NOT NULL,
    location      VARCHAR(255),
    status        tracking_status  DEFAULT 'PENDING',
    remarks       TEXT,
    timestamp     TIMESTAMP        DEFAULT CURRENT_TIMESTAMP,
    warehouse_id  INT              DEFAULT NULL,
    CONSTRAINT fk_tracking_shipment
        FOREIGN KEY (shipment_id) REFERENCES SHIPMENT(shipment_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_tracking_warehouse
        FOREIGN KEY (warehouse_id) REFERENCES WAREHOUSE(warehouse_id)
        ON DELETE SET NULL
);

-- ----------------------------------------------------------------------------
-- EER AGGREGATION: DELIVERY_ASSIGNMENT
-- Assignment_ID (PK) | Shipment_ID + Agent_ID as proper FKs
-- ----------------------------------------------------------------------------
CREATE TABLE DELIVERY_ASSIGNMENT (
    assignment_id             SERIAL             PRIMARY KEY,
    shipment_id               INT                NOT NULL,
    agent_id                  INT                NOT NULL,
    status                    assignment_status  DEFAULT 'ASSIGNED',
    assigned_date             TIMESTAMP          DEFAULT CURRENT_TIMESTAMP,
    delivery_completion_date  TIMESTAMP          DEFAULT NULL,
    CONSTRAINT fk_assign_shipment
        FOREIGN KEY (shipment_id) REFERENCES SHIPMENT(shipment_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_assign_agent
        FOREIGN KEY (agent_id) REFERENCES DELIVERY_AGENT(agent_id)
        ON DELETE RESTRICT
);

-- ----------------------------------------------------------------------------
-- EER TERNARY RELATIONSHIP: TRANSPORT
-- Shipment + Vehicle + Route | Composite UNIQUE constraint
-- ----------------------------------------------------------------------------
CREATE TABLE TRANSPORT (
    transport_id    SERIAL            PRIMARY KEY,
    shipment_id     INT               NOT NULL,
    vehicle_id      INT               NOT NULL,
    route_id        INT               NOT NULL,
    status          transport_status  DEFAULT 'SCHEDULED',
    departure_time  TIMESTAMP         DEFAULT NULL,
    arrival_time    TIMESTAMP         DEFAULT NULL,
    CONSTRAINT fk_transport_shipment
        FOREIGN KEY (shipment_id) REFERENCES SHIPMENT(shipment_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_transport_vehicle
        FOREIGN KEY (vehicle_id) REFERENCES VEHICLE(vehicle_id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_transport_route
        FOREIGN KEY (route_id) REFERENCES ROUTE(route_id)
        ON DELETE RESTRICT,
    CONSTRAINT uq_transport
        UNIQUE (shipment_id, vehicle_id, route_id)
);

-- ----------------------------------------------------------------------------
-- EER SHIPMENT–WAREHOUSE bridge table
-- ----------------------------------------------------------------------------
CREATE TABLE SHIPMENT_WAREHOUSE (
    shipment_id    INT        NOT NULL,
    warehouse_id   INT        NOT NULL,
    arrival_date   TIMESTAMP  DEFAULT CURRENT_TIMESTAMP,
    departure_date TIMESTAMP  DEFAULT NULL,
    PRIMARY KEY (shipment_id, warehouse_id),
    CONSTRAINT fk_sw_shipment
        FOREIGN KEY (shipment_id) REFERENCES SHIPMENT(shipment_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_sw_warehouse
        FOREIGN KEY (warehouse_id) REFERENCES WAREHOUSE(warehouse_id)
        ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- EER UNION (CATEGORY): PAYMENT
-- Payer = CUSTOMER or ADMIN (union type via payer_type)
-- ----------------------------------------------------------------------------
CREATE TABLE PAYMENT (
    payment_id        SERIAL          PRIMARY KEY,
    shipment_id       INT             NOT NULL,
    payer_id          INT             NOT NULL,
    payer_type        payer_type      NOT NULL,
    amount            NUMERIC(10,2)   NOT NULL,
    mode              payment_mode    NOT NULL,
    status            payment_status  DEFAULT 'PENDING',
    payment_date      TIMESTAMP       DEFAULT NULL,
    transaction_date  TIMESTAMP       DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_payment_shipment
        FOREIGN KEY (shipment_id) REFERENCES SHIPMENT(shipment_id)
        ON DELETE RESTRICT
);

-- ============================================================================
-- SECTION 3: AUDIT LOG
-- ============================================================================

CREATE TABLE AUDIT_LOG (
    log_id      SERIAL       PRIMARY KEY,
    table_name  VARCHAR(50)  NOT NULL,
    action_type VARCHAR(20)  NOT NULL,
    record_id   INT          NOT NULL,
    old_value   TEXT,
    new_value   TEXT,
    changed_by  VARCHAR(100),
    changed_at  TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_table  ON AUDIT_LOG(table_name);
CREATE INDEX idx_audit_action ON AUDIT_LOG(action_type);
CREATE INDEX idx_audit_date   ON AUDIT_LOG(changed_at);

-- ============================================================================
-- SECTION 4: ARCHIVE TABLE
-- ============================================================================

CREATE TABLE SHIPMENT_ARCHIVE (
    archive_id     SERIAL       PRIMARY KEY,
    shipment_id    INT,
    customer_id    INT,
    receiver_name  VARCHAR(100),
    status         VARCHAR(20),
    booking_date   TIMESTAMP,
    archived_date  TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- SECTION 5: TRIGGERS (PostgreSQL uses trigger functions)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Trigger 1: Increment customer total_shipments on INSERT
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_after_shipment_insert()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE CUSTOMER
    SET total_shipments = total_shipments + 1
    WHERE customer_id = NEW.customer_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_after_shipment_insert
AFTER INSERT ON SHIPMENT
FOR EACH ROW EXECUTE FUNCTION fn_after_shipment_insert();

-- ----------------------------------------------------------------------------
-- Trigger 2: Decrement total_shipments + audit on DELETE
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_after_shipment_delete()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE CUSTOMER
    SET total_shipments = total_shipments - 1
    WHERE customer_id = OLD.customer_id;

    INSERT INTO AUDIT_LOG (table_name, action_type, record_id, old_value, new_value)
    VALUES ('SHIPMENT', 'DELETE', OLD.shipment_id,
            CONCAT('Status:', OLD.status, ', Customer:', OLD.customer_id),
            NULL);
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_after_shipment_delete
AFTER DELETE ON SHIPMENT
FOR EACH ROW EXECUTE FUNCTION fn_after_shipment_delete();

-- ----------------------------------------------------------------------------
-- Trigger 3: Increment agent total_deliveries when assignment COMPLETED
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_after_delivery_complete()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status = 'COMPLETED' AND OLD.status <> 'COMPLETED' THEN
        UPDATE DELIVERY_AGENT
        SET total_deliveries = total_deliveries + 1
        WHERE agent_id = NEW.agent_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_after_delivery_complete
AFTER UPDATE ON DELIVERY_ASSIGNMENT
FOR EACH ROW EXECUTE FUNCTION fn_after_delivery_complete();

-- ----------------------------------------------------------------------------
-- Trigger 4: Auto-create TRACKING entry on SHIPMENT status change (BEFORE)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_before_shipment_update()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status <> OLD.status THEN
        INSERT INTO TRACKING (shipment_id, location, status, remarks)
        VALUES (
            NEW.shipment_id,
            CASE NEW.status
                WHEN 'PENDING'    THEN 'Customer Location'
                WHEN 'IN_TRANSIT' THEN 'In Transit'
                WHEN 'DELIVERED'  THEN 'Delivered'
                WHEN 'CANCELLED'  THEN 'Cancelled'
            END,
            CASE NEW.status
                WHEN 'PENDING'    THEN 'PENDING'::tracking_status
                WHEN 'IN_TRANSIT' THEN 'IN_TRANSIT'::tracking_status
                WHEN 'DELIVERED'  THEN 'DELIVERED'::tracking_status
                WHEN 'CANCELLED'  THEN 'FAILED'::tracking_status
            END,
            CONCAT('Status changed from ', OLD.status, ' to ', NEW.status)
        );
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_before_shipment_update
BEFORE UPDATE ON SHIPMENT
FOR EACH ROW EXECUTE FUNCTION fn_before_shipment_update();

-- ----------------------------------------------------------------------------
-- Trigger 5: Validate vehicle capacity before TRANSPORT insert
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_validate_vehicle_capacity()
RETURNS TRIGGER AS $$
DECLARE
    v_cap     NUMERIC(8,2);
    s_weight  NUMERIC(10,3);
BEGIN
    SELECT capacity INTO v_cap
    FROM VEHICLE WHERE vehicle_id = NEW.vehicle_id;

    SELECT SUM(weight) INTO s_weight
    FROM PACKAGE WHERE shipment_id = NEW.shipment_id;

    IF s_weight > v_cap THEN
        RAISE EXCEPTION 'Vehicle capacity insufficient for shipment weight';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_validate_vehicle_capacity
BEFORE INSERT ON TRANSPORT
FOR EACH ROW EXECUTE FUNCTION fn_validate_vehicle_capacity();

-- ----------------------------------------------------------------------------
-- Trigger 6: Validate agent AVAILABLE before DELIVERY_ASSIGNMENT insert
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_validate_agent_availability()
RETURNS TRIGGER AS $$
DECLARE
    a_status agent_availability;
BEGIN
    SELECT availability_status INTO a_status
    FROM DELIVERY_AGENT WHERE agent_id = NEW.agent_id;

    IF a_status <> 'AVAILABLE' THEN
        RAISE EXCEPTION 'Agent is not available for assignment';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_validate_agent_availability
BEFORE INSERT ON DELIVERY_ASSIGNMENT
FOR EACH ROW EXECUTE FUNCTION fn_validate_agent_availability();

-- ----------------------------------------------------------------------------
-- Trigger 7: Auto-assign nearest WAREHOUSE after TRACKING insert
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_auto_assign_warehouse()
RETURNS TRIGGER AS $$
DECLARE
    wh_id      INT;
    dest_city  VARCHAR(50);
BEGIN
    SELECT destination_city INTO dest_city
    FROM SHIPMENT WHERE shipment_id = NEW.shipment_id;

    SELECT warehouse_id INTO wh_id
    FROM WAREHOUSE WHERE city = dest_city
    LIMIT 1;

    IF wh_id IS NOT NULL AND NEW.warehouse_id IS NULL THEN
        UPDATE TRACKING
        SET warehouse_id = wh_id
        WHERE tracking_id = NEW.tracking_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_auto_assign_warehouse
AFTER INSERT ON TRACKING
FOR EACH ROW EXECUTE FUNCTION fn_auto_assign_warehouse();

-- ----------------------------------------------------------------------------
-- Trigger 8: Audit PAYMENT status changes
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_payment_status_change()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status <> OLD.status THEN
        INSERT INTO AUDIT_LOG (table_name, action_type, record_id, old_value, new_value)
        VALUES ('PAYMENT', 'UPDATE', OLD.payment_id,
                CONCAT('Status:', OLD.status, ', Amount:', OLD.amount),
                CONCAT('Status:', NEW.status, ', Amount:', NEW.amount));
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_payment_status_change
AFTER UPDATE ON PAYMENT
FOR EACH ROW EXECUTE FUNCTION fn_payment_status_change();

-- ----------------------------------------------------------------------------
-- Triggers 9-11: SHIPMENT audit (INSERT / UPDATE / DELETE)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_audit_shipment_insert()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO AUDIT_LOG (table_name, action_type, record_id, new_value)
    VALUES ('SHIPMENT', 'INSERT', NEW.shipment_id,
            CONCAT('Customer:', NEW.customer_id, ', Status:', NEW.status));
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_shipment_insert
AFTER INSERT ON SHIPMENT
FOR EACH ROW EXECUTE FUNCTION fn_audit_shipment_insert();

-- ⚠️ Note: trg_after_shipment_insert also fires AFTER INSERT.
-- PostgreSQL fires triggers in alphabetical order, so both run fine.

CREATE OR REPLACE FUNCTION fn_audit_shipment_update()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO AUDIT_LOG (table_name, action_type, record_id, old_value, new_value)
    VALUES ('SHIPMENT', 'UPDATE', NEW.shipment_id,
            CONCAT('Status:', OLD.status),
            CONCAT('Status:', NEW.status));
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_shipment_update
AFTER UPDATE ON SHIPMENT
FOR EACH ROW EXECUTE FUNCTION fn_audit_shipment_update();

CREATE OR REPLACE FUNCTION fn_audit_shipment_delete()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO AUDIT_LOG (table_name, action_type, record_id, old_value)
    VALUES ('SHIPMENT', 'DELETE', OLD.shipment_id,
            CONCAT('Status:', OLD.status, ', Customer:', OLD.customer_id));
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_shipment_delete
AFTER DELETE ON SHIPMENT
FOR EACH ROW EXECUTE FUNCTION fn_audit_shipment_delete();

-- ============================================================================
-- SECTION 6: STORED PROCEDURES (PostgreSQL uses FUNCTIONS with plpgsql)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Procedure 1: Create Shipment
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_create_shipment(
    p_customer_id       INT,
    p_receiver_name     VARCHAR(100),
    p_destination_city  VARCHAR(50),
    p_weight            NUMERIC(10,3),
    p_dimensions        VARCHAR(100),
    p_fragile_flag      BOOLEAN,
    OUT p_shipment_id   INT,
    OUT p_package_id    INT,
    OUT p_message       VARCHAR(255)
)
LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM CUSTOMER WHERE customer_id = p_customer_id) THEN
        p_message     := 'Invalid customer ID';
        p_shipment_id := NULL;
        p_package_id  := NULL;
        RETURN;
    END IF;

    INSERT INTO SHIPMENT (customer_id, receiver_name, destination_city, booking_date, status)
    VALUES (p_customer_id, p_receiver_name, p_destination_city, NOW(), 'PENDING')
    RETURNING shipment_id INTO p_shipment_id;

    INSERT INTO PACKAGE (shipment_id, weight, dimensions, fragile_flag)
    VALUES (p_shipment_id, p_weight, p_dimensions, p_fragile_flag)
    RETURNING package_id INTO p_package_id;

    INSERT INTO TRACKING (shipment_id, location, status, remarks)
    VALUES (p_shipment_id, 'Customer Location', 'PENDING', 'Shipment booked successfully');

    p_message := 'Shipment created successfully';

EXCEPTION WHEN OTHERS THEN
    p_message     := CONCAT('Error: ', SQLERRM);
    p_shipment_id := NULL;
    p_package_id  := NULL;
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 2: Assign Delivery Agent
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_assign_delivery_agent(
    p_shipment_id      INT,
    p_agent_id         INT,
    p_vehicle_id       INT,
    p_route_id         INT,
    OUT p_assignment_id INT,
    OUT p_message       VARCHAR(255)
)
LANGUAGE plpgsql AS $$
DECLARE
    v_agent_status   agent_availability;
    v_vehicle_status vehicle_status;
BEGIN
    SELECT availability_status INTO v_agent_status
    FROM DELIVERY_AGENT WHERE agent_id = p_agent_id;

    SELECT status INTO v_vehicle_status
    FROM VEHICLE WHERE vehicle_id = p_vehicle_id;

    IF v_agent_status <> 'AVAILABLE' THEN
        p_message       := 'Agent is not available';
        p_assignment_id := NULL;
        RETURN;
    END IF;

    IF v_vehicle_status <> 'ACTIVE' THEN
        p_message       := 'Vehicle is not active';
        p_assignment_id := NULL;
        RETURN;
    END IF;

    UPDATE DELIVERY_AGENT SET availability_status = 'BUSY' WHERE agent_id = p_agent_id;
    UPDATE SHIPMENT SET status = 'IN_TRANSIT' WHERE shipment_id = p_shipment_id;

    INSERT INTO DELIVERY_ASSIGNMENT (shipment_id, agent_id, status, assigned_date)
    VALUES (p_shipment_id, p_agent_id, 'ASSIGNED', NOW())
    RETURNING assignment_id INTO p_assignment_id;

    INSERT INTO TRANSPORT (shipment_id, vehicle_id, route_id, status)
    VALUES (p_shipment_id, p_vehicle_id, p_route_id, 'SCHEDULED');

    p_message := 'Agent assigned successfully';

EXCEPTION WHEN OTHERS THEN
    p_message       := CONCAT('Error: ', SQLERRM);
    p_assignment_id := NULL;
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 3: Process Payment
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_process_payment(
    p_shipment_id   INT,
    p_payer_id      INT,
    p_payer_type    payer_type,
    p_amount        NUMERIC(10,2),
    p_mode          payment_mode,
    OUT p_payment_id INT,
    OUT p_message    VARCHAR(255)
)
LANGUAGE plpgsql AS $$
DECLARE
    already_paid INT;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM SHIPMENT WHERE shipment_id = p_shipment_id) THEN
        p_message    := 'Shipment not found';
        p_payment_id := NULL;
        RETURN;
    END IF;

    SELECT COUNT(*) INTO already_paid
    FROM PAYMENT WHERE shipment_id = p_shipment_id AND status = 'COMPLETED';

    IF already_paid > 0 THEN
        p_message    := 'Payment already completed for this shipment';
        p_payment_id := NULL;
        RETURN;
    END IF;

    INSERT INTO PAYMENT (shipment_id, payer_id, payer_type, amount, mode, status, payment_date)
    VALUES (p_shipment_id, p_payer_id, p_payer_type, p_amount, p_mode, 'COMPLETED', NOW())
    RETURNING payment_id INTO p_payment_id;

    p_message := 'Payment processed successfully';

EXCEPTION WHEN OTHERS THEN
    p_message    := CONCAT('Error: ', SQLERRM);
    p_payment_id := NULL;
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 4: Update Shipment Status
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_update_shipment_status(
    p_shipment_id  INT,
    p_new_status   shipment_status,
    p_location     VARCHAR(255),
    p_remarks      TEXT,
    OUT p_message  VARCHAR(255)
)
LANGUAGE plpgsql AS $$
BEGIN
    UPDATE SHIPMENT
    SET status        = p_new_status,
        delivery_date = CASE WHEN p_new_status = 'DELIVERED' THEN NOW() ELSE delivery_date END
    WHERE shipment_id = p_shipment_id;

    INSERT INTO TRACKING (shipment_id, location, status, remarks)
    VALUES (
        p_shipment_id,
        p_location,
        CASE p_new_status
            WHEN 'PENDING'    THEN 'PENDING'::tracking_status
            WHEN 'IN_TRANSIT' THEN 'IN_TRANSIT'::tracking_status
            WHEN 'DELIVERED'  THEN 'DELIVERED'::tracking_status
            WHEN 'CANCELLED'  THEN 'FAILED'::tracking_status
        END,
        p_remarks
    );

    IF p_new_status IN ('DELIVERED', 'CANCELLED') THEN
        UPDATE DELIVERY_ASSIGNMENT
        SET status                   = 'COMPLETED',
            delivery_completion_date = NOW()
        WHERE shipment_id = p_shipment_id
          AND status NOT IN ('COMPLETED', 'FAILED');

        UPDATE DELIVERY_AGENT
        SET availability_status = 'AVAILABLE'
        WHERE agent_id IN (
            SELECT agent_id FROM DELIVERY_ASSIGNMENT
            WHERE shipment_id = p_shipment_id
        );
    END IF;

    p_message := CONCAT('Status updated to ', p_new_status);

EXCEPTION WHEN OTHERS THEN
    p_message := CONCAT('Error: ', SQLERRM);
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 5: Cancel Shipment
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_cancel_shipment(
    p_shipment_id  INT,
    OUT p_message  VARCHAR(255)
)
LANGUAGE plpgsql AS $$
DECLARE
    current_status shipment_status;
BEGIN
    SELECT status INTO current_status
    FROM SHIPMENT WHERE shipment_id = p_shipment_id;

    IF current_status = 'DELIVERED' THEN
        p_message := 'Cannot cancel a delivered shipment';
        RETURN;
    END IF;

    IF current_status = 'CANCELLED' THEN
        p_message := 'Shipment already cancelled';
        RETURN;
    END IF;

    UPDATE SHIPMENT SET status = 'CANCELLED' WHERE shipment_id = p_shipment_id;

    INSERT INTO TRACKING (shipment_id, location, status, remarks)
    VALUES (p_shipment_id, 'Cancelled', 'FAILED', 'Shipment cancelled');

    UPDATE DELIVERY_AGENT
    SET availability_status = 'AVAILABLE'
    WHERE agent_id IN (
        SELECT agent_id FROM DELIVERY_ASSIGNMENT
        WHERE shipment_id = p_shipment_id
          AND status NOT IN ('COMPLETED', 'FAILED')
    );

    p_message := 'Shipment cancelled successfully';

EXCEPTION WHEN OTHERS THEN
    p_message := CONCAT('Error: ', SQLERRM);
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 6: Get Shipment Details
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_get_shipment_details(p_shipment_id INT)
RETURNS TABLE (
    shipment_id      INT,
    status           TEXT,
    booking_date     TIMESTAMP,
    delivery_date    TIMESTAMP,
    receiver_name    VARCHAR(100),
    destination_city VARCHAR(50),
    customer_name    VARCHAR(100),
    customer_phone   VARCHAR(15),
    customer_email   VARCHAR(100),
    customer_address VARCHAR(255),
    customer_city    VARCHAR(50),
    package_id       INT,
    weight           NUMERIC(10,3),
    dimensions       VARCHAR(100),
    fragile_flag     BOOLEAN,
    tracking_id      INT,
    location         VARCHAR(255),
    tracking_status  TEXT,
    tracking_time    TIMESTAMP,
    remarks          TEXT,
    payment_id       INT,
    amount           NUMERIC(10,2),
    payment_mode     TEXT,
    payment_status   TEXT,
    payment_date     TIMESTAMP,
    agent_id         INT,
    agent_name       VARCHAR(100),
    total_deliveries INT,
    rating           NUMERIC(3,2)
)
LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT
        s.shipment_id,
        s.status::TEXT,
        s.booking_date,
        s.delivery_date,
        s.receiver_name,
        s.destination_city,
        u.name            AS customer_name,
        u.phone           AS customer_phone,
        u.email           AS customer_email,
        c.address         AS customer_address,
        c.city            AS customer_city,
        p.package_id,
        p.weight,
        p.dimensions,
        p.fragile_flag,
        t.tracking_id,
        t.location,
        t.status::TEXT    AS tracking_status,
        t.timestamp       AS tracking_time,
        t.remarks,
        pay.payment_id,
        pay.amount,
        pay.mode::TEXT    AS payment_mode,
        pay.status::TEXT  AS payment_status,
        pay.payment_date,
        da.agent_id,
        ua.name           AS agent_name,
        da.total_deliveries,
        da.rating
    FROM SHIPMENT s
    JOIN CUSTOMER          c   ON s.customer_id  = c.customer_id
    JOIN USER_ACCOUNT      u   ON c.customer_id  = u.user_id
    LEFT JOIN PACKAGE      p   ON s.shipment_id  = p.shipment_id
    LEFT JOIN TRACKING     t   ON s.shipment_id  = t.shipment_id
    LEFT JOIN PAYMENT      pay ON s.shipment_id  = pay.shipment_id
    LEFT JOIN DELIVERY_ASSIGNMENT da_a ON s.shipment_id = da_a.shipment_id
    LEFT JOIN DELIVERY_AGENT      da   ON da_a.agent_id = da.agent_id
    LEFT JOIN USER_ACCOUNT        ua   ON da.agent_id   = ua.user_id
    WHERE s.shipment_id = p_shipment_id
    ORDER BY t.timestamp DESC;
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 7: Get Dashboard Summary
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_get_dashboard_summary()
RETURNS TABLE (
    total_shipments   BIGINT,
    pending           BIGINT,
    in_transit        BIGINT,
    delivered         BIGINT,
    cancelled         BIGINT,
    total_customers   BIGINT,
    available_agents  BIGINT,
    total_agents      BIGINT,
    active_vehicles   BIGINT,
    total_revenue     NUMERIC
)
LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT
        (SELECT COUNT(*) FROM SHIPMENT),
        (SELECT COUNT(*) FROM SHIPMENT WHERE status = 'PENDING'),
        (SELECT COUNT(*) FROM SHIPMENT WHERE status = 'IN_TRANSIT'),
        (SELECT COUNT(*) FROM SHIPMENT WHERE status = 'DELIVERED'),
        (SELECT COUNT(*) FROM SHIPMENT WHERE status = 'CANCELLED'),
        (SELECT COUNT(*) FROM CUSTOMER),
        (SELECT COUNT(*) FROM DELIVERY_AGENT WHERE availability_status = 'AVAILABLE'),
        (SELECT COUNT(*) FROM DELIVERY_AGENT),
        (SELECT COUNT(*) FROM VEHICLE WHERE status = 'ACTIVE'),
        (SELECT COALESCE(SUM(amount), 0) FROM PAYMENT WHERE status = 'COMPLETED');
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 8: Search Shipments
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_search_shipments(p_search_term VARCHAR(100))
RETURNS TABLE (
    shipment_id      INT,
    status           TEXT,
    booking_date     TIMESTAMP,
    delivery_date    TIMESTAMP,
    receiver_name    VARCHAR(100),
    destination_city VARCHAR(50),
    customer_name    VARCHAR(100),
    current_location VARCHAR(255),
    current_status   TEXT
)
LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT
        s.shipment_id,
        s.status::TEXT,
        s.booking_date,
        s.delivery_date,
        s.receiver_name,
        s.destination_city,
        u.name              AS customer_name,
        t.location          AS current_location,
        t.status::TEXT      AS current_status
    FROM SHIPMENT s
    JOIN CUSTOMER     c ON s.customer_id = c.customer_id
    JOIN USER_ACCOUNT u ON c.customer_id = u.user_id
    LEFT JOIN (
        SELECT DISTINCT ON (TRACKING.shipment_id)
            TRACKING.shipment_id, TRACKING.location, TRACKING.status
        FROM TRACKING
        ORDER BY TRACKING.shipment_id, TRACKING.tracking_id DESC
    ) t ON s.shipment_id = t.shipment_id
    WHERE s.shipment_id::TEXT ILIKE CONCAT('%', p_search_term, '%')
       OR s.receiver_name     ILIKE CONCAT('%', p_search_term, '%')
       OR u.name               ILIKE CONCAT('%', p_search_term, '%')
       OR s.destination_city   ILIKE CONCAT('%', p_search_term, '%')
    ORDER BY s.booking_date DESC;
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 9: Generate Delivery Report
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_generate_delivery_report(
    p_start_date TIMESTAMP,
    p_end_date   TIMESTAMP
)
RETURNS TABLE (
    agent_id         INT,
    agent_name       VARCHAR(100),
    phone            VARCHAR(15),
    role             TEXT,
    total_deliveries INT,
    rating           NUMERIC(3,2),
    total_assignments BIGINT,
    completed        BIGINT,
    failed           BIGINT
)
LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT
        da.agent_id,
        u.name          AS agent_name,
        u.phone,
        da.role::TEXT,
        da.total_deliveries,
        da.rating,
        COUNT(a.assignment_id)                                    AS total_assignments,
        SUM(CASE WHEN a.status = 'COMPLETED' THEN 1 ELSE 0 END)  AS completed,
        SUM(CASE WHEN a.status = 'FAILED'    THEN 1 ELSE 0 END)  AS failed
    FROM DELIVERY_AGENT da
    JOIN USER_ACCOUNT u ON da.agent_id = u.user_id
    LEFT JOIN DELIVERY_ASSIGNMENT a
           ON da.agent_id = a.agent_id
          AND a.assigned_date BETWEEN p_start_date AND p_end_date
    GROUP BY da.agent_id, u.name, u.phone, da.role, da.total_deliveries, da.rating
    ORDER BY da.total_deliveries DESC;
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 10: Calculate Agent Ratings (cursor-style using FOR loop)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_calculate_agent_ratings()
RETURNS TEXT
LANGUAGE plpgsql AS $$
DECLARE
    rec              RECORD;
    v_completed      INT;
    v_new_rating     NUMERIC(3,2);
BEGIN
    FOR rec IN
        SELECT agent_id, COUNT(assignment_id) AS total_assign
        FROM DELIVERY_ASSIGNMENT
        GROUP BY agent_id
    LOOP
        SELECT COUNT(*) INTO v_completed
        FROM DELIVERY_ASSIGNMENT
        WHERE agent_id = rec.agent_id AND status = 'COMPLETED';

        IF rec.total_assign > 0 THEN
            v_new_rating := (v_completed::NUMERIC / rec.total_assign) * 5;
            UPDATE DELIVERY_AGENT SET rating = v_new_rating WHERE agent_id = rec.agent_id;
        END IF;
    END LOOP;

    RETURN 'Agent ratings calculated successfully';
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 11: Process Pending Payments (cursor-style)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_process_pending_payments()
RETURNS TEXT
LANGUAGE plpgsql AS $$
DECLARE
    rec      RECORD;
    v_count  INT := 0;
BEGIN
    FOR rec IN
        SELECT payment_id FROM PAYMENT
        WHERE status = 'PENDING'
        ORDER BY transaction_date
    LOOP
        UPDATE PAYMENT
        SET status = 'COMPLETED', payment_date = NOW()
        WHERE payment_id = rec.payment_id;
        v_count := v_count + 1;
    END LOOP;

    RETURN CONCAT('Processed ', v_count, ' pending payments');
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 12: Update Warehouse Inventory (cursor-style)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_update_warehouse_inventory()
RETURNS TEXT
LANGUAGE plpgsql AS $$
DECLARE
    rec            RECORD;
    v_active_count INT;
BEGIN
    FOR rec IN SELECT warehouse_id FROM WAREHOUSE LOOP
        SELECT COUNT(*) INTO v_active_count
        FROM SHIPMENT_WAREHOUSE
        WHERE warehouse_id = rec.warehouse_id AND departure_date IS NULL;

        INSERT INTO AUDIT_LOG (table_name, action_type, record_id, new_value)
        VALUES ('WAREHOUSE', 'INVENTORY_UPDATE', rec.warehouse_id,
                CONCAT('Active shipments: ', v_active_count));
    END LOOP;

    RETURN 'Warehouse inventory updated';
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 13: Bulk Status Update (cursor-style)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_bulk_status_update(
    p_old_status shipment_status,
    p_new_status shipment_status,
    p_days_old   INT
)
RETURNS TEXT
LANGUAGE plpgsql AS $$
DECLARE
    rec     RECORD;
    v_count INT := 0;
BEGIN
    FOR rec IN
        SELECT shipment_id FROM SHIPMENT
        WHERE status = p_old_status
          AND (NOW() - booking_date) >= (p_days_old || ' days')::INTERVAL
    LOOP
        UPDATE SHIPMENT SET status = p_new_status WHERE shipment_id = rec.shipment_id;
        v_count := v_count + 1;
    END LOOP;

    RETURN CONCAT('Updated ', v_count, ' shipments');
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 14: Generate Monthly Revenue (cursor-style)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_generate_monthly_revenue(p_year INT, p_month INT)
RETURNS TABLE (
    customer_id   INT,
    customer_name VARCHAR(100),
    total_amount  NUMERIC(10,2)
)
LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT
        c.customer_id,
        u.name::VARCHAR(100),
        SUM(p.amount)::NUMERIC(10,2)
    FROM CUSTOMER c
    JOIN USER_ACCOUNT u ON c.customer_id = u.user_id
    JOIN PAYMENT p      ON c.customer_id = p.payer_id
                       AND p.payer_type  = 'CUSTOMER'
    WHERE p.status = 'COMPLETED'
      AND EXTRACT(YEAR  FROM p.payment_date) = p_year
      AND EXTRACT(MONTH FROM p.payment_date) = p_month
    GROUP BY c.customer_id, u.name
    ORDER BY SUM(p.amount) DESC;
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 15: Archive Old Shipments (cursor-style)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_archive_old_shipments(p_months_old INT)
RETURNS TEXT
LANGUAGE plpgsql AS $$
DECLARE
    rec     RECORD;
    v_count INT := 0;
BEGIN
    FOR rec IN
        SELECT shipment_id, customer_id, receiver_name, status, booking_date
        FROM SHIPMENT
        WHERE status IN ('DELIVERED', 'CANCELLED')
          AND (NOW() - booking_date) >= (p_months_old * 30 || ' days')::INTERVAL
    LOOP
        INSERT INTO SHIPMENT_ARCHIVE (shipment_id, customer_id, receiver_name, status, booking_date)
        VALUES (rec.shipment_id, rec.customer_id, rec.receiver_name, rec.status::TEXT, rec.booking_date);
        v_count := v_count + 1;
    END LOOP;

    RETURN CONCAT('Archived ', v_count, ' shipments');
END;
$$;

-- ----------------------------------------------------------------------------
-- Procedure 16: Get Audit Log
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION sp_get_audit_log(
    p_table_name VARCHAR(50),
    p_days_back  INT
)
RETURNS TABLE (
    log_id      INT,
    table_name  VARCHAR(50),
    action_type VARCHAR(20),
    record_id   INT,
    old_value   TEXT,
    new_value   TEXT,
    changed_by  VARCHAR(100),
    changed_at  TIMESTAMP
)
LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT a.log_id, a.table_name, a.action_type, a.record_id,
           a.old_value, a.new_value, a.changed_by, a.changed_at
    FROM AUDIT_LOG a
    WHERE a.table_name = p_table_name
      AND a.changed_at >= NOW() - (p_days_back || ' days')::INTERVAL
    ORDER BY a.changed_at DESC;
END;
$$;

-- ============================================================================
-- END OF POSTGRESQL SCHEMA
-- ============================================================================