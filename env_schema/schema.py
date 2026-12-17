"""Validate and coerce environment variables against a declarative schema."""

import os

_DEFAULTS = {
    "strict": False,
    "prefix": "",
}


def configure(partial):
    """Merge runtime defaults."""
    if isinstance(partial, dict):
        _DEFAULTS.update(partial)


def get_defaults():
    """Return a copy of the current defaults."""
    return dict(_DEFAULTS)


class EnvValidationError(ValueError):
    """Raised when one or more variables do not match the schema."""

    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__("; ".join(self.problems))


_TRUE = {"1", "true", "yes", "on", "y", "t"}
_FALSE = {"0", "false", "no", "off", "n", "f"}


def _coerce(name, raw, kind):
    if kind is str or kind is None:
        return raw
    if kind is int:
        try:
            return int(raw)
        except ValueError:
            raise ValueError("%s: %r is not an integer" % (name, raw))
    if kind is float:
        try:
            return float(raw)
        except ValueError:
            raise ValueError("%s: %r is not a number" % (name, raw))
    if kind is bool:
        low = raw.strip().lower()
        if low in _TRUE:
            return True
        if low in _FALSE:
            return False
        raise ValueError("%s: %r is not a boolean" % (name, raw))
    if kind is list:
        return [part.strip() for part in raw.split(",") if part.strip()]
    raise ValueError("%s: unsupported type %r" % (name, kind))


class Field:
    """One variable in the schema."""

    def __init__(self, type=str, required=False, default=None, choices=None,
                 name=None):
        self.type = type
        self.required = required
        self.default = default
        self.choices = choices
        self.name = name

    def resolve(self, name, raw):
        if raw is None:
            if self.required and self.default is None:
                raise ValueError("%s: missing required variable" % name)
            value = self.default
            if value is None:
                return None
            return value
        value = _coerce(name, raw, self.type)
        if self.choices is not None and value not in self.choices:
            raise ValueError("%s: %r is not one of %s" % (name, value, self.choices))
        return value


class EnvSchema:
    """Declarative environment schema.

    ``fields`` maps a variable name to a :class:`Field` or to a shorthand:
    a type (``int``), ``True`` for a required string, or ``False`` for an
    optional string.
    """

    def __init__(self, fields, prefix=None, strict=None):
        self._prefix = _DEFAULTS["prefix"] if prefix is None else prefix
        self._strict = _DEFAULTS["strict"] if strict is None else strict
        self._fields = {}
        for key, spec in (fields or {}).items():
            self._fields[key] = self._normalise(spec)

    @staticmethod
    def _normalise(spec):
        if isinstance(spec, Field):
            return spec
        if spec is True:
            return Field(required=True)
        if spec is False or spec is None:
            return Field()
        if isinstance(spec, type):
            return Field(type=spec)
        if isinstance(spec, dict):
            return Field(**spec)
        raise TypeError("unsupported field spec: %r" % (spec,))

    def load(self, env=None):
        """Validate and return a dict of typed values."""
        source = os.environ if env is None else env
        problems = []
        out = {}
        for key, field in self._fields.items():
            var = self._prefix + key
            try:
                out[key] = field.resolve(var, source.get(var))
            except ValueError as exc:
                problems.append(str(exc))
        if self._strict:
            known = {self._prefix + k for k in self._fields}
            for var in source:
                if var.startswith(self._prefix) and var not in known:
                    problems.append("%s: unknown variable" % var)
        if problems:
            raise EnvValidationError(problems)
        return out

    def validate(self, env=None):
        """Return the list of problems, empty when everything is fine."""
        try:
            self.load(env)
        except EnvValidationError as exc:
            return exc.problems
        return []
