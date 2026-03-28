import json
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Payment
from apps.tests.models import Test, UserTest
from .services.payme import PaymeService
import base64
import json
from django.conf import settings
class CheckPaymentAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, payment_id):
        payment = get_object_or_404(Payment, id=payment_id, user=request.user)

        if payment.status != 'paid':
            return Response({"status": "pending"})

        user_test = UserTest.objects.get(
            user=request.user,
            test=payment.test
        )

        return Response({
            "status": "paid",
            "user_test_id": user_test.id
        })
def generate_payme_url(payment):
    data = {
        "m": settings.PAYME["MERCHANT_ID"],
        "ac": {
            "payment_id": payment.id
        },
        "a": int(payment.amount * 100),  # tiyin
        "c": "https://testforexam.adxamov.uz/payment-success"
    }

    encoded = base64.b64encode(json.dumps(data).encode()).decode()

    return f"{settings.PAYME['CHECKOUT_URL']}/{encoded}"

# 🔥 TEST START API
class StartTestAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, slug):
        test = get_object_or_404(Test, slug=slug)

        # bepul test
        if test.price == 0:
            user_test, _ = UserTest.objects.get_or_create(
                user=request.user,
                test=test
            )
            return Response({
                "status": "started",
                "user_test_id": user_test.id
            })

        # pullik test
        payment = Payment.objects.create(
            user=request.user,
            test=test,
            amount=test.price
        )

        checkout_url = generate_payme_url(payment)
        return Response({
            "status": "payment_required",
            "payment_id": payment.id,
            "checkout_url": checkout_url
        })
def check_auth(request):
    auth = request.headers.get("Authorization")

    if not auth or not auth.startswith("Basic "):
        return False

    try:
        encoded = auth.split(" ")[1]
        decoded = base64.b64decode(encoded).decode()

        login, key = decoded.split(":")

        return (
            login == settings.PAYME["MERCHANT_ID"] and
            key == settings.PAYME["SECRET_KEY"]
        )
    except Exception:
        return False
@csrf_exempt
def payme_callback(request):
    if not check_auth(request):
        return JsonResponse({"error": "Unauthorized"}, status=401)
    data = json.loads(request.body)

    method = data.get("method")
    params = data.get("params", {})

    if method == "CheckPerformTransaction":
        result = PaymeService.check_perform_transaction(params)

    elif method == "CreateTransaction":
        result = PaymeService.create_transaction(params)

    elif method == "PerformTransaction":
        result = PaymeService.perform_transaction(params)

    else:
        return JsonResponse({
        "jsonrpc": "2.0",
        "error": {
            "code": -32601,
            "message": "Method not found"
        },
        "id": data.get("id")
    })

    return JsonResponse({
    "jsonrpc": "2.0",
    "result": result,
    "id": data.get("id")
})


# 🔐 TEST ACCESS
class TestAccessAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_test_id):
        user_test = get_object_or_404(UserTest, id=user_test_id, user=request.user)

        if user_test.test.price > 0:
            is_paid = Payment.objects.filter(
                user=request.user,
                test=user_test.test,
                status='paid'
            ).exists()

            if not is_paid:
                return Response({"error": "To‘lov qilinmagan"}, status=403)

        return Response({
            "test": user_test.test.title,
            "remaining_time": user_test.remaining_time()
        })