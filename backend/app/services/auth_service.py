from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.users import UserAccount, Customer, AdminUser, DeliveryAgent, BikeAgent, TruckAgent
from app.schemas.user_schema import UserLoginSchema, CustomerCreate, AgentCreate
from app.utils.security import verify_password, get_password_hash, create_access_token
from app.models.enums import UserRole, AgentRole
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

def authenticate_user(db: Session, login_data: UserLoginSchema):
    user = db.query(UserAccount).filter(UserAccount.email == login_data.email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    
    if not verify_password(login_data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        
    access_token = create_access_token(data={"sub": str(user.user_id), "role": user.role.value})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.user_id,
        "role": user.role
    }

def register_customer(db: Session, customer_data: CustomerCreate):
    # Check if email exists
    if db.query(UserAccount).filter(UserAccount.email == customer_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_password = get_password_hash(customer_data.password)
    
    # Create UserAccount
    new_user = UserAccount(
        name=customer_data.name,
        email=customer_data.email,
        phone=customer_data.phone,
        password=hashed_password,
        role=UserRole.CUSTOMER
    )
    db.add(new_user)
    db.flush() # To get the auto-generated user_id
    
    # Create Customer details
    new_customer = Customer(
        customer_id=new_user.user_id,
        address=customer_data.address,
        city=customer_data.city
    )
    db.add(new_customer)
    db.commit()
    db.refresh(new_user)
    return new_user

def register_agent(db: Session, agent_data: AgentCreate):
    """Register a new delivery agent (courier)"""
    logger.info(f"Beginning agent registration: email={agent_data.email}, role={agent_data.agent_role}")
    
    # Check if email already exists
    existing_user = db.query(UserAccount).filter(UserAccount.email == agent_data.email).first()
    if existing_user:
        logger.warning(f"Email already registered: {agent_data.email}")
        raise HTTPException(status_code=400, detail="Email already registered")
    
    try:
        # Hash password
        hashed_password = get_password_hash(agent_data.password)
        logger.debug("Password hashed successfully")
        
        # Create UserAccount record
        new_user = UserAccount(
            name=agent_data.name,
            email=agent_data.email,
            phone=agent_data.phone,
            password=hashed_password,
            role=UserRole.DELIVERY_AGENT
        )
        db.add(new_user)
        db.flush()  # Get the auto-generated user_id
        logger.info(f"UserAccount created with user_id={new_user.user_id}")
        
        # Create DeliveryAgent record
        new_agent = DeliveryAgent(
            agent_id=new_user.user_id,
            role=agent_data.agent_role
        )
        db.add(new_agent)
        logger.info(f"DeliveryAgent created with agent_id={new_user.user_id}, role={agent_data.agent_role}")
        
        # Create specialized agent records (BIKE or TRUCK only - GENERAL agents don't have subtypes)
        if agent_data.agent_role == AgentRole.BIKE_AGENT:
            logger.info(f"Creating BIKE_AGENT subtype for agent_id={new_user.user_id}")
            license_no = agent_data.bike_license_no or f"BIKE-{new_user.user_id:05d}"
            max_load = agent_data.max_load_small if agent_data.max_load_small is not None else 50.00
            
            bike_agent = BikeAgent(
                agent_id=new_user.user_id,
                bike_license_no=license_no,
                max_load_small=max_load
            )
            db.add(bike_agent)
            logger.info(f"BikeAgent created: license={license_no}, max_load={max_load}")
            
        elif agent_data.agent_role == AgentRole.TRUCK_AGENT:
            logger.info(f"Creating TRUCK_AGENT subtype for agent_id={new_user.user_id}")
            license_no = agent_data.truck_license_no or f"TRUCK-{new_user.user_id:05d}"
            heavy_capacity = agent_data.heavy_capacity if agent_data.heavy_capacity is not None else 5000.00
            
            truck_agent = TruckAgent(
                agent_id=new_user.user_id,
                truck_license_no=license_no,
                heavy_capacity=heavy_capacity
            )
            db.add(truck_agent)
            logger.info(f"TruckAgent created: license={license_no}, capacity={heavy_capacity}")
            
        else:
            logger.info(f"GENERAL agent - no specialized subtype required")
        
        # Commit all changes
        logger.info("Committing transaction to database")
        db.commit()
        logger.info(f"Successfully committed agent registration for {agent_data.email}")
        
        # Refresh to get any server-side defaults
        db.refresh(new_user)
        logger.info(f"Agent registration complete: user_id={new_user.user_id}")
        return new_user
        
    except HTTPException:
        # Re-raise HTTPExceptions (like 400 errors)
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Agent registration failed: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Agent registration failed: {str(e)}"
        )
