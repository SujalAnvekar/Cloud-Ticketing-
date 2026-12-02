import uuid
from sqlalchemy import Column, Integer, String,Enum,DateTime,func,BigInteger,Boolean,Uuid,Text,ForeignKey
from connection.database import Base
from sqlalchemy.orm import relationship

class Login(Base):
    __tablename__="login"

    id=Column(Uuid(as_uuid=True),primary_key=True,default=uuid.uuid4,index=True)
    username=Column(String(100),nullable=False)
    name=Column(String(100),nullable=False)
    phone=Column(BigInteger,nullable=False,unique=True)
    password=Column(String(100),nullable=False)
    type = Column(Enum("admin","user","operator",name="user_roles"),nullable=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    updated_at = Column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now(),nullable=False)
    is_active=Column(Boolean,default=True,nullable=False)


# -------------------------------------------------------------------
    role_id = Column(Uuid(as_uuid=True), ForeignKey("roles.id"), nullable=False)
    role = relationship("Role", back_populates="users")


class Ticket(Base):
    __tablename__="tickets"

    id=Column(Uuid(as_uuid=True),primary_key=True,default=uuid.uuid4,index=True)
    title=Column(String(200),nullable=False)
    description=Column(Text,nullable=False)
    status=Column(Enum("open","in_progress","closed",name="ticket_status"),default="open",nullable=False)
    priority=Column(Enum("low","medium","high",name="ticket_priority"),default="medium",nullable=False)
    created_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    updated_at = Column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now(),nullable=False)
    is_active=Column(Boolean,default=True,nullable=False)





# ----------------------------------------------------

class Role(Base):
    __tablename__="roles"

    id=Column(Uuid(as_uuid=True),primary_key=True,default=uuid.uuid4,index=True)
    role=Column(String(50),nullable=False,unique=True)

    users=relationship("Login",back_populates="role")