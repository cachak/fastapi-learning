from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any
from app.models.database import get_db
from app.models.user import User
from app.libraries.soap_client import WeatherSoapClient, PaymentSoapClient
from app.utils.authorization import check_permission

router = APIRouter(prefix="/soap", tags=["soap"])

# Weather SOAP endpoints
@router.get("/weather/country/{country_code}")
def get_country_name(
    country_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        client = WeatherSoapClient()
        country_name = client.get_country_name(country_code)
        return {"country_code": country_code, "country_name": country_name}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching country name: {str(e)}"
        )

@router.get("/weather/currency/{country_code}")
def get_country_currency(
    country_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        client = WeatherSoapClient()
        currency = client.get_country_currency(country_code)
        return {"country_code": country_code, "currency": currency}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching country currency: {str(e)}"
        )

@router.get("/weather/countries")
def list_countries(
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        client = WeatherSoapClient()
        countries = client.list_of_countries_by_name()
        return {"countries": countries}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing countries: {str(e)}"
        )

# Payment SOAP endpoints
@router.post("/payment/process")
def process_payment(
    payment_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        client = PaymentSoapClient()
        result = client.process_payment(payment_data)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing payment: {str(e)}"
        )

@router.get("/payment/status/{payment_id}")
def get_payment_status(
    payment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        client = PaymentSoapClient()
        status = client.get_payment_status(payment_id)
        return {"payment_id": payment_id, "status": status}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching payment status: {str(e)}"
        )

@router.post("/payment/refund")
def refund_payment(
    refund_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        client = PaymentSoapClient()
        result = client.refund_payment(refund_data)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing refund: {str(e)}"
        )