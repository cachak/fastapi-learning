from zeep import Client, Settings
from typing import Dict, Any, Optional, List
import os
from app.core.config import settings

class SoapClient:
    def __init__(self, wsdl_url: str, username: Optional[str] = None, password: Optional[str] = None):
        self.wsdl_url = wsdl_url
        self.username = username
        self.password = password
        
        # Configure settings
        soap_settings = Settings(strict=False, xml_huge_tree=True)
        
        # Create client
        self.client = Client(wsdl=wsdl_url, settings=soap_settings)
        
        # Set authentication if provided
        if username and password:
            self.client.set_default_soapheaders([
                {
                    'Username': username,
                    'Password': password
                }
            ])

    def call_service(self, service_name: str, **kwargs) -> Any:
        try:
            service = getattr(self.client.service, service_name)
            return service(**kwargs)
        except Exception as e:
            print(f"Error calling service {service_name}: {e}")
            raise

    def get_available_services(self) -> list:
        return list(self.client.wsdl.services.keys())

    def get_service_operations(self, service_name: str) -> list:
        service = self.client.wsdl.services.get(service_name)
        if not service:
            raise ValueError(f"Service {service_name} not found")
        
        operations = []
        for port in service.ports.values():
            for operation in port.binding.operations.values():
                operations.append(operation.name)
        
        return operations

# Example usage
class WeatherSoapClient(SoapClient):
    def __init__(self):
        super().__init__(
            wsdl_url=settings.WEATHER_SOAP_WSDL_URL or "http://webservices.oorsprong.org/websamples.countryinfo/CountryInfoService.wso?WSDL"
        )

    def get_country_name(self, country_code: str) -> str:
        return self.call_service("CountryName", sCountryISOCode=country_code)

    def get_country_currency(self, country_code: str) -> Dict[str, str]:
        return self.call_service("CountryCurrency", sCountryISOCode=country_code)

    def list_of_countries_by_name(self) -> Dict[str, Any]:
        return self.call_service("ListOfCountryNamesByName")

class PaymentSoapClient(SoapClient):
    def __init__(self, username: str = None, password: str = None):
        super().__init__(
            wsdl_url=settings.PAYMENT_SOAP_WSDL_URL or "https://example.com/payment-service?wsdl",
            username=username or settings.PAYMENT_SOAP_USERNAME,
            password=password or settings.PAYMENT_SOAP_PASSWORD
        )

    def process_payment(self, payment_data: Dict[str, Any]) -> Dict[str, Any]:
        return self.call_service("ProcessPayment", **payment_data)

    def get_payment_status(self, payment_id: str) -> Dict[str, Any]:
        return self.call_service("GetPaymentStatus", paymentId=payment_id)

    def refund_payment(self, refund_data: Dict[str, Any]) -> Dict[str, Any]:
        return self.call_service("RefundPayment", **refund_data)