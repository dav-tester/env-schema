# env-schema

Validate and coerce environment variables against a small declarative schema.
No dependencies.

## Install

```sh
pip install env-schema
```

## Usage

```python
from env_schema import EnvSchema, Field

schema = EnvSchema({
    "HOST": str,                                  # optional string
    "PORT": Field(type=int, default=8080),
    "DEBUG": bool,
    "MODE": Field(type=str, choices=["dev", "prod"], default="dev"),
    "HOSTS": list,
})

config = schema.load()          # reads os.environ
# {'HOST': None, 'PORT': 8080, 'DEBUG': True, 'MODE': 'dev', 'HOSTS': ['a', 'b']}
```

`load()` raises `EnvValidationError` with **every** problem at once, so one
run tells you everything that is wrong:

```python
from env_schema import EnvValidationError

try:
    config = schema.load()
except EnvValidationError as exc:
    for problem in exc.problems:
        print(problem)
```

## Field options

| option | meaning |
| --- | --- |
| `type` | `str`, `int`, `float`, `bool` or `list` |
| `required` | fail when the variable is missing |
| `default` | value used when the variable is missing |
| `choices` | allowed values |

Shorthands: `True` = required string, `False` = optional string, a type object
= optional field of that type, a dict = keyword arguments for `Field`.

## Schema options

| option | meaning |
| --- | --- |
| `prefix` | read `PREFIX + NAME` |
| `strict` | reject variables with the prefix that are not in the schema |

`validate(env=None)` returns the list of problems instead of raising.

## License

MIT
