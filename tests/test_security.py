import hashlib
import hmac
import time

from app.utils.security import verify_webhook_signature


SECRET = "test-secret"
PAYLOAD = b'{"event_type":"POST_NOTIFICATION"}'


def generate_signature(payload, timestamp):

    message = timestamp.encode() + b"." + payload

    return hmac.new(
        SECRET.encode(),
        message,
        hashlib.sha256
    ).hexdigest()


def test_valid_signature():

    timestamp = str(int(time.time()))
    signature = generate_signature(PAYLOAD, timestamp)

    assert verify_webhook_signature(
        PAYLOAD, SECRET, timestamp, signature
    ) is True


def test_invalid_signature():

    timestamp = str(int(time.time()))

    assert verify_webhook_signature(
        PAYLOAD, SECRET, timestamp, "invalid"
    ) is False


def test_modified_payload():

    timestamp = str(int(time.time()))
    signature = generate_signature(PAYLOAD, timestamp)

    assert verify_webhook_signature(
        b'{"modified":true}',
        SECRET,
        timestamp,
        signature
    ) is False


def test_expired_timestamp():

    timestamp = str(int(time.time()) - 600)
    signature = generate_signature(PAYLOAD, timestamp)

    assert verify_webhook_signature(
        PAYLOAD, SECRET, timestamp, signature
    ) is False


def test_invalid_timestamp():

    assert verify_webhook_signature(
        PAYLOAD, SECRET, "invalid", "invalid"
    ) is False


def test_future_timestamp():

    timestamp = str(int(time.time()) + 600)
    signature = generate_signature(PAYLOAD, timestamp)

    assert verify_webhook_signature(
        PAYLOAD, SECRET, timestamp, signature
    ) is False


def test_wrong_secret():

    timestamp = str(int(time.time()))
    signature = generate_signature(PAYLOAD, timestamp)

    assert verify_webhook_signature(
        PAYLOAD, "wrong-secret", timestamp, signature
    ) is False