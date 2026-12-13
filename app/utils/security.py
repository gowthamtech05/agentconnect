import hashlib
import hmac
import time


def verify_webhook_signature(
    payload: bytes,
    secret: str,
    timestamp: str,
    signature: str
) -> bool:

    try:
        request_time = int(timestamp)
    except (ValueError, TypeError):
        return False

    current_time = int(time.time())

    if abs(current_time - request_time) > 300:
        return False

    message = timestamp.encode() + b"." + payload

    expected_signature = hmac.new(
        secret.encode(),
        message,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(
        expected_signature,
        signature
    )