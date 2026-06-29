import functools
import logging

logger = logging.getLogger(__name__)


class AuthenticationError(Exception):
    pass


class AuthorizationError(Exception):
    pass


def require_auth(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        context = kwargs.get("auth_context")
        if context is None and args:
            for arg in args:
                if isinstance(arg, dict) and "authenticated" in arg:
                    context = arg
                    break

        if not context or not context.get("authenticated"):
            logger.warning("Unauthenticated access attempt to %s", func.__name__)
            raise AuthenticationError("Authentication required")

        return func(*args, **kwargs)

    return wrapper


def require_role(role):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            context = kwargs.get("auth_context")
            if context is None and args:
                for arg in args:
                    if isinstance(arg, dict) and "roles" in arg:
                        context = arg
                        break

            if not context or not context.get("authenticated"):
                logger.warning(
                    "Unauthenticated access attempt to %s", func.__name__
                )
                raise AuthenticationError("Authentication required")

            user_roles = context.get("roles", [])
            if role not in user_roles:
                logger.warning(
                    "Unauthorized access attempt to %s by user %s (missing role: %s)",
                    func.__name__,
                    context.get("user_id", "unknown"),
                    role,
                )
                raise AuthorizationError(f"Role '{role}' required")

            return func(*args, **kwargs)

        return wrapper

    return decorator
