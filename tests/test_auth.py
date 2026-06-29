import pytest

from src.utils.auth import (
    AuthenticationError,
    AuthorizationError,
    require_auth,
    require_role,
)


class TestRequireAuth:
    def test_raises_when_no_context(self):
        @require_auth
        def protected():
            return "secret"

        with pytest.raises(AuthenticationError):
            protected()

    def test_raises_when_not_authenticated(self):
        @require_auth
        def protected(auth_context=None):
            return "secret"

        with pytest.raises(AuthenticationError):
            protected(auth_context={"authenticated": False})

    def test_passes_when_authenticated(self):
        @require_auth
        def protected(auth_context=None):
            return "secret"

        result = protected(auth_context={"authenticated": True})
        assert result == "secret"


class TestRequireRole:
    def test_raises_when_missing_role(self):
        @require_role("admin")
        def admin_action(auth_context=None):
            return "admin stuff"

        with pytest.raises(AuthorizationError):
            admin_action(auth_context={"authenticated": True, "roles": ["user"]})

    def test_passes_when_role_present(self):
        @require_role("admin")
        def admin_action(auth_context=None):
            return "admin stuff"

        result = admin_action(
            auth_context={"authenticated": True, "roles": ["user", "admin"]}
        )
        assert result == "admin stuff"

    def test_raises_when_not_authenticated(self):
        @require_role("admin")
        def admin_action(auth_context=None):
            return "admin stuff"

        with pytest.raises(AuthenticationError):
            admin_action(auth_context={"authenticated": False, "roles": ["admin"]})


class TestRequireAuthPositionalArg:
    def test_finds_context_in_positional_args(self):
        @require_auth
        def protected(ctx):
            return "secret"

        result = protected({"authenticated": True})
        assert result == "secret"

    def test_raises_when_positional_arg_not_authenticated(self):
        @require_auth
        def protected(ctx):
            return "secret"

        with pytest.raises(AuthenticationError):
            protected({"authenticated": False})


class TestRequireRolePositionalArg:
    def test_finds_context_in_positional_args(self):
        @require_role("admin")
        def admin_action(ctx):
            return "admin stuff"

        result = admin_action({"authenticated": True, "roles": ["admin"]})
        assert result == "admin stuff"

    def test_raises_when_positional_arg_missing_role(self):
        @require_role("admin")
        def admin_action(ctx):
            return "admin stuff"

        with pytest.raises(AuthorizationError):
            admin_action({"authenticated": True, "roles": ["user"]})
