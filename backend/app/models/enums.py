from enum import Enum

class UserRole(str, Enum):
    CUSTOMER = 'CUSTOMER'
    ADMIN = 'ADMIN'
    DELIVERY_AGENT = 'DELIVERY_AGENT'

class AgentRole(str, Enum):
    BIKE_AGENT = 'BIKE_AGENT'
    TRUCK_AGENT = 'TRUCK_AGENT'
    GENERAL = 'GENERAL'

class AgentAvailability(str, Enum):
    AVAILABLE = 'AVAILABLE'
    BUSY = 'BUSY'
    OFF_DUTY = 'OFF_DUTY'

class ShipmentStatus(str, Enum):
    PENDING = 'PENDING'
    IN_TRANSIT = 'IN_TRANSIT'
    DELIVERED = 'DELIVERED'
    CANCELLED = 'CANCELLED'

class TrackingStatus(str, Enum):
    PENDING = 'PENDING'
    IN_TRANSIT = 'IN_TRANSIT'
    DELIVERED = 'DELIVERED'
    FAILED = 'FAILED'

class VehicleType(str, Enum):
    BIKE = 'BIKE'
    TRUCK = 'TRUCK'
    VAN = 'VAN'
    CAR = 'CAR'

class VehicleStatus(str, Enum):
    ACTIVE = 'ACTIVE'
    INACTIVE = 'INACTIVE'
    MAINTENANCE = 'MAINTENANCE'

class PaymentMode(str, Enum):
    CARD = 'CARD'
    CASH = 'CASH'
    CHEQUE = 'CHEQUE'
    ONLINE_TRANSFER = 'ONLINE_TRANSFER'
    WALLET = 'WALLET'

class PaymentStatus(str, Enum):
    PENDING = 'PENDING'
    COMPLETED = 'COMPLETED'
    FAILED = 'FAILED'
    REFUNDED = 'REFUNDED'

class PayerType(str, Enum):
    CUSTOMER = 'CUSTOMER'
    ADMIN = 'ADMIN'

class AssignmentStatus(str, Enum):
    ASSIGNED = 'ASSIGNED'
    IN_PROGRESS = 'IN_PROGRESS'
    COMPLETED = 'COMPLETED'
    FAILED = 'FAILED'

class TransportStatus(str, Enum):
    SCHEDULED = 'SCHEDULED'
    IN_TRANSIT = 'IN_TRANSIT'
    COMPLETED = 'COMPLETED'
    CANCELLED = 'CANCELLED'
