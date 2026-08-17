from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """gusPRagst399Q-UpNoykubZejg6TMO8uINwEYqvXBd4=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_fc_records(
    request: Request,
    db: Session,
):

    query = db.query(models.FcRecords)

    fc_records_all = query.all()
    fc_records_all = (
        [new_data.to_dict() for new_data in fc_records_all]
        if fc_records_all
        else fc_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fc_records_all": fc_records_all},
    }
    return res


async def get_fc_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FcRecords)
    query = query.filter(and_(models.FcRecords.id == id))

    fc_records_one = query.first()

    fc_records_one = (
        (
            fc_records_one.to_dict()
            if hasattr(fc_records_one, "to_dict")
            else vars(fc_records_one)
        )
        if fc_records_one
        else fc_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fc_records_one": fc_records_one},
    }
    return res


async def get_invoices(
    request: Request,
    db: Session,
):

    query = db.query(models.Invoices)

    invoices_all = query.all()
    invoices_all = (
        [new_data.to_dict() for new_data in invoices_all]
        if invoices_all
        else invoices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_all": invoices_all},
    }
    return res


async def get_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    invoices_one = query.first()

    invoices_one = (
        (
            invoices_one.to_dict()
            if hasattr(invoices_one, "to_dict")
            else vars(invoices_one)
        )
        if invoices_one
        else invoices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_one": invoices_one},
    }
    return res


async def post_invoices(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvoices,
):
    invoice_number: str = raw_data.invoice_number
    quotation_id: Union[int, float] = raw_data.quotation_id
    customer_name: str = raw_data.customer_name
    customer_phone: str = raw_data.customer_phone
    vehicle_number: str = raw_data.vehicle_number
    vehicle_make: str = raw_data.vehicle_make
    vehicle_model: str = raw_data.vehicle_model
    work_items_json: str = raw_data.work_items_json
    discount_percent: float = raw_data.discount_percent
    subtotal_amount: float = raw_data.subtotal_amount
    discount_amount: float = raw_data.discount_amount
    total_amount: float = raw_data.total_amount
    payment_status: str = raw_data.payment_status
    payment_method: str = raw_data.payment_method
    amount_paid: float = raw_data.amount_paid
    notes: str = raw_data.notes
    created_by_staff_id: Union[int, float] = raw_data.created_by_staff_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "amount_paid": amount_paid,
        "quotation_id": quotation_id,
        "total_amount": total_amount,
        "vehicle_make": vehicle_make,
        "created_at_dt": created_at_dt,
        "customer_name": customer_name,
        "updated_at_dt": updated_at_dt,
        "vehicle_model": vehicle_model,
        "customer_phone": customer_phone,
        "invoice_number": invoice_number,
        "payment_method": payment_method,
        "payment_status": payment_status,
        "vehicle_number": vehicle_number,
        "discount_amount": discount_amount,
        "subtotal_amount": subtotal_amount,
        "work_items_json": work_items_json,
        "discount_percent": discount_percent,
        "created_by_staff_id": created_by_staff_id,
    }
    new_invoices = models.Invoices(**record_to_be_added)
    db.add(new_invoices)
    db.commit()
    db.refresh(new_invoices)
    invoices_inserted_record = new_invoices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_inserted_record": invoices_inserted_record},
    }
    return res


async def get_shop_staff(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopStaff)

    shop_staff_all = query.all()
    shop_staff_all = (
        [new_data.to_dict() for new_data in shop_staff_all]
        if shop_staff_all
        else shop_staff_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_staff_all": shop_staff_all},
    }
    return res


async def get_shop_staff_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopStaff)
    query = query.filter(and_(models.ShopStaff.id == id))

    shop_staff_one = query.first()

    shop_staff_one = (
        (
            shop_staff_one.to_dict()
            if hasattr(shop_staff_one, "to_dict")
            else vars(shop_staff_one)
        )
        if shop_staff_one
        else shop_staff_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_staff_one": shop_staff_one},
    }
    return res


async def post_shop_staff(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopStaff,
):
    user_id: Union[int, float] = raw_data.user_id
    staff_code: str = raw_data.staff_code
    role_name: str = raw_data.role_name
    full_name: str = raw_data.full_name
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "role_name": role_name,
        "staff_code": staff_code,
        "created_at_dt": created_at_dt,
    }
    new_shop_staff = models.ShopStaff(**record_to_be_added)
    db.add(new_shop_staff)
    db.commit()
    db.refresh(new_shop_staff)
    shop_staff_inserted_record = new_shop_staff.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_staff_inserted_record": shop_staff_inserted_record},
    }
    return res


async def put_shop_staff_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopStaffId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    staff_code: str = raw_data.staff_code
    role_name: str = raw_data.role_name
    full_name: str = raw_data.full_name
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShopStaff)
    query = query.filter(and_(models.ShopStaff.id == id))
    shop_staff_edited_record = query.first()

    if shop_staff_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "role_name": role_name,
            "staff_code": staff_code,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(shop_staff_edited_record, key, value)

        db.commit()

        db.refresh(shop_staff_edited_record)

        shop_staff_edited_record = (
            shop_staff_edited_record.to_dict()
            if hasattr(shop_staff_edited_record, "to_dict")
            else vars(shop_staff_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_staff_edited_record": shop_staff_edited_record},
    }
    return res


async def get_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.Settings)

    settings_all = query.all()
    settings_all = (
        [new_data.to_dict() for new_data in settings_all]
        if settings_all
        else settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_all": settings_all},
    }
    return res


async def get_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Settings)
    query = query.filter(and_(models.Settings.id == id))

    settings_one = query.first()

    settings_one = (
        (
            settings_one.to_dict()
            if hasattr(settings_one, "to_dict")
            else vars(settings_one)
        )
        if settings_one
        else settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_one": settings_one},
    }
    return res


async def get_quotations(
    request: Request,
    db: Session,
):

    query = db.query(models.Quotations)

    quotations_all = query.all()
    quotations_all = (
        [new_data.to_dict() for new_data in quotations_all]
        if quotations_all
        else quotations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quotations_all": quotations_all},
    }
    return res


async def get_quotations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quotations)
    query = query.filter(and_(models.Quotations.id == id))

    quotations_one = query.first()

    quotations_one = (
        (
            quotations_one.to_dict()
            if hasattr(quotations_one, "to_dict")
            else vars(quotations_one)
        )
        if quotations_one
        else quotations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quotations_one": quotations_one},
    }
    return res


async def post_quotations(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuotations,
):
    quote_number: str = raw_data.quote_number
    customer_name: str = raw_data.customer_name
    customer_phone: str = raw_data.customer_phone
    vehicle_number: str = raw_data.vehicle_number
    vehicle_make: str = raw_data.vehicle_make
    vehicle_model: str = raw_data.vehicle_model
    work_items_json: str = raw_data.work_items_json
    discount_percent: float = raw_data.discount_percent
    subtotal_amount: float = raw_data.subtotal_amount
    discount_amount: float = raw_data.discount_amount
    total_amount: float = raw_data.total_amount
    notes: str = raw_data.notes
    status: str = raw_data.status
    created_by_staff_id: Union[int, float] = raw_data.created_by_staff_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "status": status,
        "quote_number": quote_number,
        "total_amount": total_amount,
        "vehicle_make": vehicle_make,
        "created_at_dt": created_at_dt,
        "customer_name": customer_name,
        "updated_at_dt": updated_at_dt,
        "vehicle_model": vehicle_model,
        "customer_phone": customer_phone,
        "vehicle_number": vehicle_number,
        "discount_amount": discount_amount,
        "subtotal_amount": subtotal_amount,
        "work_items_json": work_items_json,
        "discount_percent": discount_percent,
        "created_by_staff_id": created_by_staff_id,
    }
    new_quotations = models.Quotations(**record_to_be_added)
    db.add(new_quotations)
    db.commit()
    db.refresh(new_quotations)
    quotations_inserted_record = new_quotations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quotations_inserted_record": quotations_inserted_record},
    }
    return res


async def put_quotations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuotationsId,
):
    id: str = raw_data.id
    quote_number: str = raw_data.quote_number
    customer_name: str = raw_data.customer_name
    customer_phone: str = raw_data.customer_phone
    vehicle_number: str = raw_data.vehicle_number
    vehicle_make: str = raw_data.vehicle_make
    vehicle_model: str = raw_data.vehicle_model
    work_items_json: str = raw_data.work_items_json
    discount_percent: float = raw_data.discount_percent
    subtotal_amount: float = raw_data.subtotal_amount
    discount_amount: float = raw_data.discount_amount
    total_amount: float = raw_data.total_amount
    notes: str = raw_data.notes
    status: str = raw_data.status
    created_by_staff_id: Union[int, float] = raw_data.created_by_staff_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Quotations)
    query = query.filter(and_(models.Quotations.id == id))
    quotations_edited_record = query.first()

    if quotations_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "status": status,
            "quote_number": quote_number,
            "total_amount": total_amount,
            "vehicle_make": vehicle_make,
            "created_at_dt": created_at_dt,
            "customer_name": customer_name,
            "updated_at_dt": updated_at_dt,
            "vehicle_model": vehicle_model,
            "customer_phone": customer_phone,
            "vehicle_number": vehicle_number,
            "discount_amount": discount_amount,
            "subtotal_amount": subtotal_amount,
            "work_items_json": work_items_json,
            "discount_percent": discount_percent,
            "created_by_staff_id": created_by_staff_id,
        }.items():
            setattr(quotations_edited_record, key, value)

        db.commit()

        db.refresh(quotations_edited_record)

        quotations_edited_record = (
            quotations_edited_record.to_dict()
            if hasattr(quotations_edited_record, "to_dict")
            else vars(quotations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quotations_edited_record": quotations_edited_record},
    }
    return res


async def post_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostSettings,
):
    shop_name: str = raw_data.shop_name
    shop_address: str = raw_data.shop_address
    shop_phone: str = raw_data.shop_phone
    shop_email: str = raw_data.shop_email
    gst_number: str = raw_data.gst_number
    logo_url: str = raw_data.logo_url
    whatsapp_quote_template: str = raw_data.whatsapp_quote_template
    whatsapp_fc_reminder_template: str = raw_data.whatsapp_fc_reminder_template
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "logo_url": logo_url,
        "shop_name": shop_name,
        "gst_number": gst_number,
        "shop_email": shop_email,
        "shop_phone": shop_phone,
        "shop_address": shop_address,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "whatsapp_quote_template": whatsapp_quote_template,
        "whatsapp_fc_reminder_template": whatsapp_fc_reminder_template,
    }
    new_settings = models.Settings(**record_to_be_added)
    db.add(new_settings)
    db.commit()
    db.refresh(new_settings)
    settings_inserted_record = new_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_inserted_record": settings_inserted_record},
    }
    return res


async def put_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSettingsId,
):
    id: str = raw_data.id
    shop_name: str = raw_data.shop_name
    shop_address: str = raw_data.shop_address
    shop_phone: str = raw_data.shop_phone
    shop_email: str = raw_data.shop_email
    gst_number: str = raw_data.gst_number
    logo_url: str = raw_data.logo_url
    whatsapp_quote_template: str = raw_data.whatsapp_quote_template
    whatsapp_fc_reminder_template: str = raw_data.whatsapp_fc_reminder_template
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Settings)
    query = query.filter(and_(models.Settings.id == id))
    settings_edited_record = query.first()

    if settings_edited_record:
        for key, value in {
            "id": id,
            "logo_url": logo_url,
            "shop_name": shop_name,
            "gst_number": gst_number,
            "shop_email": shop_email,
            "shop_phone": shop_phone,
            "shop_address": shop_address,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "whatsapp_quote_template": whatsapp_quote_template,
            "whatsapp_fc_reminder_template": whatsapp_fc_reminder_template,
        }.items():
            setattr(settings_edited_record, key, value)

        db.commit()

        db.refresh(settings_edited_record)

        settings_edited_record = (
            settings_edited_record.to_dict()
            if hasattr(settings_edited_record, "to_dict")
            else vars(settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_edited_record": settings_edited_record},
    }
    return res


async def delete_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Settings)
    query = query.filter(and_(models.Settings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        settings_deleted = record_to_delete.to_dict()
    else:
        settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_deleted": settings_deleted},
    }
    return res


async def delete_quotations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quotations)
    query = query.filter(and_(models.Quotations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quotations_deleted = record_to_delete.to_dict()
    else:
        quotations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quotations_deleted": quotations_deleted},
    }
    return res


async def post_fc_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostFcRecords,
):
    customer_name: str = raw_data.customer_name
    customer_phone: str = raw_data.customer_phone
    vehicle_number: str = raw_data.vehicle_number
    vehicle_make: str = raw_data.vehicle_make
    vehicle_model: str = raw_data.vehicle_model
    fc_due_date_dt: str = convert_to_datetime(raw_data.fc_due_date_dt)
    last_notified_at_dt: str = convert_to_datetime(raw_data.last_notified_at_dt)
    notes: str = raw_data.notes
    created_by_staff_id: Union[int, float] = raw_data.created_by_staff_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "vehicle_make": vehicle_make,
        "created_at_dt": created_at_dt,
        "customer_name": customer_name,
        "vehicle_model": vehicle_model,
        "customer_phone": customer_phone,
        "fc_due_date_dt": fc_due_date_dt,
        "vehicle_number": vehicle_number,
        "created_by_staff_id": created_by_staff_id,
        "last_notified_at_dt": last_notified_at_dt,
    }
    new_fc_records = models.FcRecords(**record_to_be_added)
    db.add(new_fc_records)
    db.commit()
    db.refresh(new_fc_records)
    fc_records_inserted_record = new_fc_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fc_records_inserted_record": fc_records_inserted_record},
    }
    return res


async def put_fc_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFcRecordsId,
):
    id: str = raw_data.id
    customer_name: str = raw_data.customer_name
    customer_phone: str = raw_data.customer_phone
    vehicle_number: str = raw_data.vehicle_number
    vehicle_make: str = raw_data.vehicle_make
    vehicle_model: str = raw_data.vehicle_model
    fc_due_date_dt: str = convert_to_datetime(raw_data.fc_due_date_dt)
    last_notified_at_dt: str = convert_to_datetime(raw_data.last_notified_at_dt)
    notes: str = raw_data.notes
    created_by_staff_id: Union[int, float] = raw_data.created_by_staff_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FcRecords)
    query = query.filter(and_(models.FcRecords.id == id))
    fc_records_edited_record = query.first()

    if fc_records_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "vehicle_make": vehicle_make,
            "created_at_dt": created_at_dt,
            "customer_name": customer_name,
            "vehicle_model": vehicle_model,
            "customer_phone": customer_phone,
            "fc_due_date_dt": fc_due_date_dt,
            "vehicle_number": vehicle_number,
            "created_by_staff_id": created_by_staff_id,
            "last_notified_at_dt": last_notified_at_dt,
        }.items():
            setattr(fc_records_edited_record, key, value)

        db.commit()

        db.refresh(fc_records_edited_record)

        fc_records_edited_record = (
            fc_records_edited_record.to_dict()
            if hasattr(fc_records_edited_record, "to_dict")
            else vars(fc_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fc_records_edited_record": fc_records_edited_record},
    }
    return res


async def delete_fc_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FcRecords)
    query = query.filter(and_(models.FcRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fc_records_deleted = record_to_delete.to_dict()
    else:
        fc_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fc_records_deleted": fc_records_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICI3MzIxMjUyNDMwMTEuMjUuYWlkc0BuYW5kaGF0ZWNoLm9yZyIsICJ1c2VyX2lkIjogIjBiNGUyZTc0N2MwZjRiYzA5M2Y2ZmE4YjU5OGI5M2RjIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkhBUlVUSEVFU0hWIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg3NTUzODM5LCAiZXhwaXJ5X3RpbWUiOiAxNzg3NTUzODM5fdrA3sSFgeMvTtf1TFwbZRGIZDUBmgryiM90ToytwOR1RzZyc9u7ebp_lKFh00Hw20vVNhfaTV1wOkrW76zY2gE",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_03712b76b05e485fa574e4b856f0a726",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_shop_staff_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopStaff)
    query = query.filter(and_(models.ShopStaff.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_staff_deleted = record_to_delete.to_dict()
    else:
        shop_staff_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_staff_deleted": shop_staff_deleted},
    }
    return res


async def put_invoices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvoicesId,
):
    id: str = raw_data.id
    invoice_number: str = raw_data.invoice_number
    quotation_id: Union[int, float] = raw_data.quotation_id
    customer_name: str = raw_data.customer_name
    customer_phone: str = raw_data.customer_phone
    vehicle_number: str = raw_data.vehicle_number
    vehicle_make: str = raw_data.vehicle_make
    vehicle_model: str = raw_data.vehicle_model
    work_items_json: str = raw_data.work_items_json
    discount_percent: float = raw_data.discount_percent
    subtotal_amount: float = raw_data.subtotal_amount
    discount_amount: float = raw_data.discount_amount
    total_amount: float = raw_data.total_amount
    payment_status: str = raw_data.payment_status
    payment_method: str = raw_data.payment_method
    amount_paid: float = raw_data.amount_paid
    notes: str = raw_data.notes
    created_by_staff_id: Union[int, float] = raw_data.created_by_staff_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))
    invoices_edited_record = query.first()

    if invoices_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "amount_paid": amount_paid,
            "quotation_id": quotation_id,
            "total_amount": total_amount,
            "vehicle_make": vehicle_make,
            "created_at_dt": created_at_dt,
            "customer_name": customer_name,
            "updated_at_dt": updated_at_dt,
            "vehicle_model": vehicle_model,
            "customer_phone": customer_phone,
            "invoice_number": invoice_number,
            "payment_method": payment_method,
            "payment_status": payment_status,
            "vehicle_number": vehicle_number,
            "discount_amount": discount_amount,
            "subtotal_amount": subtotal_amount,
            "work_items_json": work_items_json,
            "discount_percent": discount_percent,
            "created_by_staff_id": created_by_staff_id,
        }.items():
            setattr(invoices_edited_record, key, value)

        db.commit()

        db.refresh(invoices_edited_record)

        invoices_edited_record = (
            invoices_edited_record.to_dict()
            if hasattr(invoices_edited_record, "to_dict")
            else vars(invoices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_edited_record": invoices_edited_record},
    }
    return res


async def delete_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invoices_deleted = record_to_delete.to_dict()
    else:
        invoices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_deleted": invoices_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """gusPRagst399Q-UpNoykubZejg6TMO8uINwEYqvXBd4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """gusPRagst399Q-UpNoykubZejg6TMO8uINwEYqvXBd4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
