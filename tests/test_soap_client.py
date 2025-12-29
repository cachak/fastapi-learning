import pytest
from unittest.mock import patch, MagicMock
from app.libraries.soap_client import SoapClient, WeatherSoapClient, PaymentSoapClient

def test_soap_client_initialization():
    with patch('zeep.Client') as mock_client:
        soap_client = SoapClient(
            wsdl_url="http://example.com/service?wsdl",
            username="user",
            password="pass"
        )
        
        mock_client.assert_called_once()
        assert soap_client.wsdl_url == "http://example.com/service?wsdl"
        assert soap_client.username == "user"
        assert soap_client.password == "pass"

def test_call_service():
    with patch('zeep.Client') as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        # Mock the service
        mock_service = MagicMock()
        mock_service.return_value = {"result": "success"}
        mock_client.service = {"TestService": mock_service}
        
        soap_client = SoapClient("http://example.com/service?wsdl")
        result = soap_client.call_service("TestService", param1="value1", param2="value2")
        
        assert result == {"result": "success"}
        mock_service.assert_called_once_with(param1="value1", param2="value2")

def test_weather_soap_client():
    with patch('zeep.Client') as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        # Mock the service
        mock_service = MagicMock()
        mock_service.return_value = "United States"
        mock_client.service = {"CountryName": mock_service}
        
        client = WeatherSoapClient()
        result = client.get_country_name("US")
        
        assert result == "United States"
        mock_service.assert_called_once_with(sCountryISOCode="US")

def test_payment_soap_client():
    with patch('zeep.Client') as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        # Mock the service
        mock_service = MagicMock()
        mock_service.return_value = {"payment_id": "12345", "status": "success"}
        mock_client.service = {"ProcessPayment": mock_service}
        
        client = PaymentSoapClient()
        result = client.process_payment({
            "amount": 100.00,
            "currency": "USD",
            "card_number": "4111111111111111"
        })
        
        assert result == {"payment_id": "12345", "status": "success"}
        mock_service.assert_called_once_with(
            amount=100.00,
            currency="USD",
            card_number="4111111111111111"
        )