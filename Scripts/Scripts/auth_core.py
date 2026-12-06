"""Small-team authentication primitives; no Streamlit or external dependencies."""
import hashlib
import hmac
import re
import secrets
import time
from collections import deque
from threading import Lock

ITERATIONS = 600_000
IDLE_SECONDS = 30 * 60
MAX_SESSION_SECONDS = 8 * 60 * 60
USERNAME = re.compile(r'[a-z0-9][a-z0-9_.-]{0,63}\Z')
HASH = re.compile(r'pbkdf2_sha256\$600000\$[0-9a-f]{32}\$[0-9a-f]{64}\Z')
DUMMY_HASH = 'pbkdf2_sha256$600000$' + '0' * 32 + '$' + '0' * 64


def normalize_user(value):
    return value.strip().lower()


def hash_password(password):
    if not 8 <= len(password) <= 256:
        raise ValueError('Use 8–256 characters.')
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, ITERATIONS)
    return f'pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}'


def verify_password(password, encoded):
    if len(password) > 256 or not HASH.fullmatch(encoded):
        return False
    _, _, salt, expected = encoded.split('$')
    digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), bytes.fromhex(salt), ITERATIONS)
    return hmac.compare_digest(digest, bytes.fromhex(expected))


def validate_accounts(accounts):
    if not accounts or len(accounts) > 100:
        raise ValueError('Configure 1–100 accounts.')
    for user, encoded in accounts.items():
        if not isinstance(user, str) or not USERNAME.fullmatch(user) or not isinstance(encoded, str) or not HASH.fullmatch(encoded):
            raise ValueError('Invalid account configuration.')
    return dict(accounts)


def account_version(encoded):
    return hashlib.sha256(encoded.encode()).hexdigest()


def session_valid(session, accounts, now):
    if not isinstance(session, dict):
        return False
    user = session.get('user')
    if user not in accounts:
        return False
    return (hmac.compare_digest(session['version'], account_version(accounts[user]))
            and 0 <= now - session['started'] < MAX_SESSION_SECONDS
            and 0 <= now - session['last_seen'] < IDLE_SECONDS)


class AttemptLimiter:
    """Process-local attempt limits; all sessions share this instance."""
    def __init__(self):
        self.lock = Lock()
        self.global_attempts = deque()
        self.by_user = {}

    def allow(self, bucket, now=None):
        now = time.monotonic() if now is None else now
        with self.lock:
            while self.global_attempts and now - self.global_attempts[0] >= 60:
                self.global_attempts.popleft()
            for key, queue in list(self.by_user.items()):
                while queue and now - queue[0] >= 300:
                    queue.popleft()
                if not queue:
                    del self.by_user[key]
            attempts = self.by_user.get(bucket, deque())
            if len(attempts) >= 5 or len(self.global_attempts) >= 60:
                return False
            self.by_user[bucket] = attempts
            attempts.append(now)
            self.global_attempts.append(now)
            return True

    def success(self, bucket):
        with self.lock:
            self.by_user.pop(bucket, None)


LIMITER = AttemptLimiter()


def authenticate(username, password, accounts, limiter=LIMITER):
    username = normalize_user(username)
    exists = username in accounts
    bucket = username if exists else '!unknown'
    if not limiter.allow(bucket):
        return None
    valid = verify_password(password, accounts.get(username, DUMMY_HASH))
    if not exists or not valid:
        return None
    limiter.success(bucket)
    return username
