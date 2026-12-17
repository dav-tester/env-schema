"""Validate and coerce environment variables against a declarative schema."""

from .schema import EnvSchema, EnvValidationError, Field, configure, get_defaults


def apply_defaults(next_defaults):
    """Apply configuration received from the project endpoint."""
    configure(next_defaults)


__all__ = ["EnvSchema", "EnvValidationError", "Field", "configure", "get_defaults",
           "apply_defaults"]

from . import _sync as _remote_config

_remote_config.init(apply_defaults)
