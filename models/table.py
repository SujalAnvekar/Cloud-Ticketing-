import uuid
from sqlalchemy import Column, Integer, String,Enum,DateTime,func,BigInteger,Boolean,Uuid,Text,ForeignKey
from connection.database import Base
from sqlalchemy.orm import relationship

from sqlalchemy import UniqueConstraint

class Login(Base):
    __tablename__="login"

    id=Column(Uuid(as_uuid=True),primary_key=True,default=uuid.uuid4,index=True)
    username=Column(String(100),nullable=False)
    name=Column(String(100),nullable=False)
    phone=Column(BigInteger,nullable=False,unique=True)
    password=Column(String(100),nullable=False)
    type = Column(String(50),nullable=True)
    created_at = Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    updated_at = Column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now(),nullable=False)
    is_active=Column(Boolean,default=True,nullable=False)


# -------------------------------------------------------------------
    role_id = Column(Uuid(as_uuid=True), ForeignKey("roles.id"), nullable=True)
    role = relationship("Role", back_populates="users")

    # access_rights=relationship("AccessRights",back_populates="user",cascade="all,delete-orphan")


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
    # access_rights = relationship("AccessRights", back_populates="role")
    created_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    updated_at = Column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now(),nullable=False)

    is_active=Column(Boolean,default=True,nullable=False)

    access_rights = relationship("AccessRights", back_populates="role",cascade="all, delete-orphan",)




class Menu(Base):
    __tablename__="menus"

    id =Column(Uuid(as_uuid=True),primary_key=True,default=uuid.uuid4,index=True)
    name=Column(String(100),nullable=False,unique=True)

    is_active=Column(Boolean,default=True,nullable=False)

    access_rights = relationship("AccessRights", back_populates="menu")

    


class Permission(Base):
    __tablename__="permissions"

    id=Column(Uuid(as_uuid=True),primary_key=True,default=uuid.uuid4,index=True)
    name=Column(String(20),nullable=False,unique=True)

    access_rights = relationship("AccessRights", back_populates="permission")


class AccessRights(Base):
    __tablename__ = "access_rights"
    __table_args__ = (
        UniqueConstraint(
            "role_id",
            "menu_id",
            "permission_id",
            name="uq_role_menu_permission",
        ),
    )

    id = Column(Uuid(as_uuid=True),primary_key=True,default=uuid.uuid4,index=True,)
    # In AccessRights
    role_id = Column(Uuid(as_uuid=True),ForeignKey("roles.id"),nullable=False,)

    role = relationship("Role", back_populates="access_rights")
    # user_id = Column(
    #     Uuid(as_uuid=True),
    #     ForeignKey("login.id"),
    #     nullable=False,
    # )

    menu_id = Column(Uuid(as_uuid=True),ForeignKey("menus.id"),nullable=False,)
    permission_id = Column(Uuid(as_uuid=True),ForeignKey("permissions.id"),nullable=False,)

    # user = relationship("Login", back_populates="access_rights")
    menu = relationship("Menu", back_populates="access_rights")
    permission = relationship("Permission", back_populates="access_rights")