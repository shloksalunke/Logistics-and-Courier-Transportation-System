from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.schemas.user_schema import UserLoginSchema, TokenSchema, CustomerCreate, AgentCreate, UserResponse
from app.services.auth_service import authenticate_user, register_customer, register_agent

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenSchema)
def login(login_data: UserLoginSchema, db: Session = Depends(get_db)):
    return authenticate_user(db, login_data)

@router.post("/register/customer", response_model=UserResponse)
def register_customer_endpoint(customer_data: CustomerCreate, db: Session = Depends(get_db)):
    return register_customer(db, customer_data)

@router.post("/register/agent", response_model=UserResponse)
def register_agent_endpoint(agent_data: AgentCreate, db: Session = Depends(get_db)):
    try:
        print(f"[CONTROLLER] START: agent_role={agent_data.agent_role}")
        print(f"[CONTROLLER] agent_data type: {type(agent_data)}")
        print(f"[CONTROLLER] agent_data dict: {agent_data.dict() if hasattr(agent_data, 'dict') else agent_data}")
        
        result = register_agent(db, agent_data)
        print(f"[CONTROLLER] SUCCESS")
        return result
    except Exception as e:
        print(f"[CONTROLLER] EXCEPTION: {type(e).__name__}: {str(e)}")
        import traceback
        print(traceback.format_exc())
        raise
