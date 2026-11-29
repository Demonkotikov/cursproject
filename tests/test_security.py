import pytest
from datetime import timedelta

from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_access_token,
)


class TestPasswordHashing:
    """Тесты хэширования паролей (аналог TestCard)."""

    passwords = [
        ("secret123", True),           # (пароль, ожидаем что verify вернёт True)
        ("admin123", True),
        ("", True),                    # пустой пароль тоже можно захэшировать
        ("a" * 100, True),             # длинный пароль
    ]

    @pytest.mark.parametrize("password, expected_verify", passwords)
    def test_hash_and_verify(self, password, expected_verify):
        """Хэш создаётся и проверяется."""
        hashed = get_password_hash(password)
        assert hashed != password                # хэш не равен паролю
        assert verify_password(password, hashed) is expected_verify

    wrong_passwords = [
        ("secret123", "wrong123"),
        ("admin123", "admin124"),
        ("", "notempty"),
    ]

    @pytest.mark.parametrize("real_password, wrong_password", wrong_passwords)
    def test_verify_wrong_password(self, real_password, wrong_password):
        """Неверный пароль не проходит проверку."""
        hashed = get_password_hash(real_password)
        assert verify_password(wrong_password, hashed) is False


class TestJWT:
    """Тесты JWT-токенов."""

    payloads = [
        {"sub": "admin@test.com", "role": "admin"},
        {"sub": "student@test.com", "role": "student"},
        {"sub": "x@y.z", "role": "teacher"},
    ]

    @pytest.mark.parametrize("payload", payloads)
    def test_create_and_decode(self, payload):
        """Токен создаётся и декодируется обратно в тот же payload."""
        token = create_access_token(payload)
        assert isinstance(token, str)
        decoded = decode_access_token(token)
        assert decoded is not None
        assert decoded["sub"] == payload["sub"]
        assert decoded["role"] == payload["role"]

    def test_decode_invalid_token(self):
        """Битый токен → None."""
        assert decode_access_token("not.a.jwt") is None
        assert decode_access_token("") is None
        assert decode_access_token("a.b.c") is None

    def test_decode_expired_token(self):
        """Просроченный токен → None."""
        token = create_access_token(
            {"sub": "x@y.z"},
            expires_delta=timedelta(seconds=-1),
        )
        assert decode_access_token(token) is None