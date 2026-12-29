from app.modules.identity.security import hash_password, verify_password


def test_password_round_trip() -> None:
    password_hash = hash_password("correct horse battery")
    assert "correct horse" not in password_hash
    assert verify_password("correct horse battery", password_hash)
    assert not verify_password("wrong", password_hash)


def test_missing_account_never_verifies() -> None:
    assert not verify_password("anything", None)
