"""
enterprise_middleware.py
------------------------
Enterprise Security & Middleware Suite:
1. Mikro ERP Multi-Company JSON Envelope (MD5 Password Encryption)
2. Type Safety Queue Validator (Enforcing target ERP column datatypes)
3. Shopify GraphQL Cost Points Rate Limiter (Token Bucket / Leaky Bucket)
4. Payment Gateway Security (PayTR HMAC-SHA256 Signature & iyzico Trailing Zero)
"""

import hashlib
import hmac
import base64
import datetime
import time
from typing import Dict, Any, Tuple, List

class MikroEnvelopeWrapper:
    """Wraps outgoing API requests into the mandatory Mikro ERP envelope with MD5 transient password."""
    def wrap_request(self, payload: Dict[str, Any], company_code: str = "DEF_CORP_01") -> Dict[str, Any]:
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        plain_pass = f"SecretPass_{today_str}"
        md5_hash = hashlib.md5(plain_pass.encode("utf-8")).hexdigest()

        return {
            "Mikro": {
                "ApiKey": "Mkr_Live_Secret_Key_2026_PoC",
                "CalismaYili": datetime.date.today().year,
                "FirmaKodu": company_code,
                "KullaniciKodu": "API_USR",
                "Sifre": md5_hash
            },
            "Payload": payload
        }

class TypeSafetyValidator:
    """Validates low-code API payloads against strict target ERP schema types."""
    SCHEMA_RULES = {
        "sto_kod": str,
        "sto_isim": str,
        "sto_fiyat": (float, int),
        "sto_eldeki_miktar": (float, int),
        "sto_aktif_fl": bool
    }

    def validate_payload(self, payload: Dict[str, Any]) -> Tuple[bool, List[str]]:
        errors = []
        for field, expected_type in self.SCHEMA_RULES.items():
            if field in payload:
                val = payload[field]
                if not isinstance(val, expected_type):
                    errors.append(
                        f"Type Collision on '{field}': Expected {expected_type.__name__ if hasattr(expected_type, '__name__') else expected_type}, got '{type(val).__name__}' value '{val}'."
                    )
        return len(errors) == 0, errors

class ShopifyCostPointsLimiter:
    """Leaky bucket rate limiter enforcing Shopify GraphQL query complexity cost budget."""
    def __init__(self, max_capacity: float = 1000.0, restore_rate: float = 50.0):
        self.max_capacity = max_capacity
        self.restore_rate = restore_rate
        self.current_points = max_capacity
        self.last_leak_time = time.time()

    def leak(self):
        now = time.time()
        elapsed = now - self.last_leak_time
        self.current_points = min(self.max_capacity, self.current_points + elapsed * self.restore_rate)
        self.last_leak_time = now

    def request_cost(self, query_cost: float) -> Tuple[bool, str, float]:
        self.leak()
        if self.current_points >= query_cost:
            self.current_points -= query_cost
            return True, f"Query approved. Deducted {query_cost} pts. Remaining: {round(self.current_points, 1)} pts.", 0.0
        else:
            deficit = query_cost - self.current_points
            wait_time = deficit / self.restore_rate
            return False, f"THROTTLED: Query cost {query_cost} exceeds available capacity of {round(self.current_points, 1)} pts. Please sleep for {wait_time:.2f} seconds.", wait_time

class PaymentGatewaySecurity:
    """PayTR HMAC-SHA256 signature generator/verifier and iyzico Trailing Zero simplifier."""
    @staticmethod
    def generate_paytr_hmac(merchant_oid: str, merchant_salt: str, status: str, total_amount: str, merchant_key: str) -> str:
        data_str = f"{merchant_oid}{merchant_salt}{status}{total_amount}"
        signature = hmac.new(merchant_key.encode("utf-8"), data_str.encode("utf-8"), hashlib.sha256).digest()
        return base64.b64encode(signature).decode("utf-8")

    @staticmethod
    def verify_paytr_callback(payload: Dict[str, str], merchant_salt: str, merchant_key: str) -> Tuple[bool, str]:
        expected_token = PaymentGatewaySecurity.generate_paytr_hmac(
            payload["merchant_oid"],
            merchant_salt,
            payload["status"],
            payload["total_amount"],
            merchant_key
        )
        if payload.get("hash") == expected_token:
            return True, "OK"
        return False, "REJECT"

    @staticmethod
    def simplify_iyzico_trailing_zeros(price_str: str) -> str:
        """Strips trailing zeroes from decimals for iyzico signature consistency."""
        if "." not in price_str:
            return price_str
        parts = price_str.split(".")
        integer_part = parts[0]
        decimal_part = parts[1].rstrip("0")
        if not decimal_part:
            return integer_part
        return f"{integer_part}.{decimal_part}"
