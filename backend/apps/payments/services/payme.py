import time
from django.utils import timezone
from apps.payments.models import Payment
from apps.tests.models import UserTest


class PaymeService:

    @staticmethod
    def check_perform_transaction(params):
        return {"allow": True}

    @staticmethod
    def create_transaction(params):
        transaction_id = params.get("id")
        account = params.get("account", {})
        payment_id = account.get("payment_id")

        payment = Payment.objects.get(id=payment_id)

        payment.transaction_id = transaction_id
        payment.save()

        return {
            "create_time": int(payment.created_at.timestamp() * 1000),
            "transaction": str(payment.id),
            "state": 1
        }

    @staticmethod
    def perform_transaction(params):
        transaction_id = params.get("id")

        payment = Payment.objects.get(transaction_id=transaction_id)

        if payment.status == 'paid':
            return {
                "transaction": str(payment.id),
                "state": 2
            }

        payment.status = 'paid'
        payment.save()

        # 🔥 TEST BOSHLANADI
        UserTest.objects.get_or_create(
            user=payment.user,
            test=payment.test
        )

        return {
            "transaction": str(payment.id),
            "perform_time": int(timezone.now().timestamp() * 1000),
            "state": 2
        }