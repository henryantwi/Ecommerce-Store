from django.conf import settings
from django.views . decorators.debug import sensitive_variables
import requests


@sensitive_variables('PAYSTACK_SECRET_KEY')
class Paystack:
    PAYSTACK_SECRET_KEY = settings.PAYSTACK_SECRET_KEY
    base_url = 'https://api.paystack.co'

    def verify_payment(self, ref, amount=None, *args, **kwargs):
        if settings.PAYSTACK_SIMULATE:
            return self._simulate_verify(ref, amount)

        path = f'/transaction/verify/{ref}'

        headers = {
            "Authorization": f"Bearer {self.PAYSTACK_SECRET_KEY}",
            'Content-Type': 'application/json',
        }
        url = self.base_url + path

        try:
            response = requests.get(url, headers=headers)

            # Check the HTTP response status
            if response.status_code == 200:
                response_data = response.json()
                return response_data.get('status'), response_data.get('data')
            else:
                # Handle non-200 status codes (e.g., 4xx, 5xx)
                response_data = response.json()
                return response_data.get('status'), response_data.get('message')
        
        except requests.RequestException as e:
            # Handle network-related errors, such as timeout or connection issues
            print(f"Request Exception: {e}")
            return False, "Request Exception occurred"

        except Exception as e:
            # Handle any other unexpected exceptions
            print(f"Error verifying payment: {e}")
            return False, "Error verifying payment"

    @staticmethod
    def _simulate_verify(ref, amount):
        """Mimic a successful Paystack /transaction/verify response, offline."""
        return True, {
            'reference': ref,
            'amount': amount,
            'currency': 'GHS',
            'status': 'success',
            'gateway_response': 'Simulated payment',
        }
