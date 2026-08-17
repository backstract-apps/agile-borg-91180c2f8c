from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class FcRecords(BaseModel):
    customer_name: str
    customer_phone: str
    vehicle_number: str
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    fc_due_date_dt: Any
    last_notified_at_dt: Optional[Any]=None
    notes: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadFcRecords(BaseModel):
    customer_name: str
    customer_phone: str
    vehicle_number: str
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    fc_due_date_dt: Any
    last_notified_at_dt: Optional[Any]=None
    notes: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Invoices(BaseModel):
    invoice_number: str
    quotation_id: Optional[Union[int, float]]=None
    customer_name: str
    customer_phone: str
    vehicle_number: str
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    work_items_json: str
    discount_percent: Optional[float]=None
    subtotal_amount: float
    discount_amount: Optional[float]=None
    total_amount: float
    payment_status: Optional[str]=None
    payment_method: Optional[str]=None
    amount_paid: Optional[float]=None
    notes: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadInvoices(BaseModel):
    invoice_number: str
    quotation_id: Optional[Union[int, float]]=None
    customer_name: str
    customer_phone: str
    vehicle_number: str
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    work_items_json: str
    discount_percent: Optional[float]=None
    subtotal_amount: float
    discount_amount: Optional[float]=None
    total_amount: float
    payment_status: Optional[str]=None
    payment_method: Optional[str]=None
    amount_paid: Optional[float]=None
    notes: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Quotations(BaseModel):
    quote_number: str
    customer_name: str
    customer_phone: str
    vehicle_number: str
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    work_items_json: str
    discount_percent: Optional[float]=None
    subtotal_amount: float
    discount_amount: Optional[float]=None
    total_amount: float
    notes: Optional[str]=None
    status: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadQuotations(BaseModel):
    quote_number: str
    customer_name: str
    customer_phone: str
    vehicle_number: str
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    work_items_json: str
    discount_percent: Optional[float]=None
    subtotal_amount: float
    discount_amount: Optional[float]=None
    total_amount: float
    notes: Optional[str]=None
    status: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Settings(BaseModel):
    shop_name: str
    shop_address: Optional[str]=None
    shop_phone: Optional[str]=None
    shop_email: Optional[str]=None
    gst_number: Optional[str]=None
    logo_url: Optional[str]=None
    whatsapp_quote_template: Optional[str]=None
    whatsapp_fc_reminder_template: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSettings(BaseModel):
    shop_name: str
    shop_address: Optional[str]=None
    shop_phone: Optional[str]=None
    shop_email: Optional[str]=None
    gst_number: Optional[str]=None
    logo_url: Optional[str]=None
    whatsapp_quote_template: Optional[str]=None
    whatsapp_fc_reminder_template: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopStaff(BaseModel):
    user_id: Optional[Union[int, float]]=None
    staff_code: str
    role_name: str
    full_name: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadShopStaff(BaseModel):
    user_id: Optional[Union[int, float]]=None
    staff_code: str
    role_name: str
    full_name: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInvoices(BaseModel):
    invoice_number: str = Field(..., max_length=50)
    quotation_id: Optional[int]=None
    customer_name: str = Field(..., max_length=100)
    customer_phone: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    work_items_json: str = Field(..., max_length=100)
    discount_percent: Optional[Any]=None
    subtotal_amount: Any = Field(...)
    discount_amount: Optional[Any]=None
    total_amount: Any = Field(...)
    payment_status: Optional[str]=None
    payment_method: Optional[str]=None
    amount_paid: Optional[Any]=None
    notes: Optional[str]=None
    created_by_staff_id: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopStaff(BaseModel):
    user_id: Optional[int]=None
    staff_code: str = Field(..., max_length=50)
    role_name: str = Field(..., max_length=50)
    full_name: Optional[str]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopStaffId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    staff_code: str = Field(..., max_length=50)
    role_name: str = Field(..., max_length=50)
    full_name: Optional[str]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuotations(BaseModel):
    quote_number: str = Field(..., max_length=50)
    customer_name: str = Field(..., max_length=100)
    customer_phone: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    work_items_json: str = Field(..., max_length=100)
    discount_percent: Optional[Any]=None
    subtotal_amount: Any = Field(...)
    discount_amount: Optional[Any]=None
    total_amount: Any = Field(...)
    notes: Optional[str]=None
    status: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuotationsId(BaseModel):
    id: str = Field(..., max_length=100)
    quote_number: str = Field(..., max_length=50)
    customer_name: str = Field(..., max_length=100)
    customer_phone: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    work_items_json: str = Field(..., max_length=100)
    discount_percent: Optional[Any]=None
    subtotal_amount: Any = Field(...)
    discount_amount: Optional[Any]=None
    total_amount: Any = Field(...)
    notes: Optional[str]=None
    status: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSettings(BaseModel):
    shop_name: str = Field(..., max_length=100)
    shop_address: Optional[str]=None
    shop_phone: Optional[str]=None
    shop_email: Optional[str]=None
    gst_number: Optional[str]=None
    logo_url: Optional[str]=None
    whatsapp_quote_template: Optional[str]=None
    whatsapp_fc_reminder_template: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    shop_name: str = Field(..., max_length=100)
    shop_address: Optional[str]=None
    shop_phone: Optional[str]=None
    shop_email: Optional[str]=None
    gst_number: Optional[str]=None
    logo_url: Optional[str]=None
    whatsapp_quote_template: Optional[str]=None
    whatsapp_fc_reminder_template: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFcRecords(BaseModel):
    customer_name: str = Field(..., max_length=100)
    customer_phone: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    fc_due_date_dt: str = Field(..., max_length=100)
    last_notified_at_dt: Optional[str]=None
    notes: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFcRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_name: str = Field(..., max_length=100)
    customer_phone: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    fc_due_date_dt: str = Field(..., max_length=100)
    last_notified_at_dt: Optional[str]=None
    notes: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInvoicesId(BaseModel):
    id: str = Field(..., max_length=100)
    invoice_number: str = Field(..., max_length=50)
    quotation_id: Optional[Union[int, float]]=None
    customer_name: str = Field(..., max_length=100)
    customer_phone: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_make: Optional[str]=None
    vehicle_model: Optional[str]=None
    work_items_json: str = Field(..., max_length=100)
    discount_percent: Optional[Any]=None
    subtotal_amount: Any = Field(...)
    discount_amount: Optional[Any]=None
    total_amount: Any = Field(...)
    payment_status: Optional[str]=None
    payment_method: Optional[str]=None
    amount_paid: Optional[Any]=None
    notes: Optional[str]=None
    created_by_staff_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFcRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_fc_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for get_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopStaffIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_staff_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuotationsIdQueryParams(BaseModel):
    """Query parameter validation for get_quotations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuotationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quotations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFcRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_fc_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopStaffIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_staff_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
