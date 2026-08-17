from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class FcRecords(Base):
    __tablename__ = "fc_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_name = Column(String)
    customer_phone = Column(String)
    vehicle_number = Column(String)
    vehicle_make = Column(String, nullable=True)
    vehicle_model = Column(String, nullable=True)
    fc_due_date_dt = Column(DateTime, server_default=text_sql("now()"))
    last_notified_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    notes = Column(String, nullable=True)
    created_by_staff_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Invoices(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_number = Column(String)
    quotation_id = Column(Integer, nullable=True)
    customer_name = Column(String)
    customer_phone = Column(String)
    vehicle_number = Column(String)
    vehicle_make = Column(String, nullable=True)
    vehicle_model = Column(String, nullable=True)
    work_items_json = Column(String)
    discount_percent = Column(Float, nullable=True)
    subtotal_amount = Column(Float)
    discount_amount = Column(Float, nullable=True)
    total_amount = Column(Float)
    payment_status = Column(String, nullable=True)
    payment_method = Column(String, nullable=True)
    amount_paid = Column(Float, nullable=True)
    notes = Column(String, nullable=True)
    created_by_staff_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Quotations(Base):
    __tablename__ = "quotations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quote_number = Column(String)
    customer_name = Column(String)
    customer_phone = Column(String)
    vehicle_number = Column(String)
    vehicle_make = Column(String, nullable=True)
    vehicle_model = Column(String, nullable=True)
    work_items_json = Column(String)
    discount_percent = Column(Float, nullable=True)
    subtotal_amount = Column(Float)
    discount_amount = Column(Float, nullable=True)
    total_amount = Column(Float)
    notes = Column(String, nullable=True)
    status = Column(String, nullable=True)
    created_by_staff_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    shop_name = Column(String)
    shop_address = Column(String, nullable=True)
    shop_phone = Column(String, nullable=True)
    shop_email = Column(String, nullable=True)
    gst_number = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    whatsapp_quote_template = Column(String, nullable=True)
    whatsapp_fc_reminder_template = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ShopStaff(Base):
    __tablename__ = "shop_staff"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    staff_code = Column(String)
    role_name = Column(String)
    full_name = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


