"""The served-surface facade: the route methods that stay generated tools.

The connector serves one tool per route. A route in
:data:`vaultwarden_mcp.api._effects.HAND_REGISTERED_ROUTES` is served by a
hand-registered tool (closed named output model, destructive confirmation
gate); every other route is served by the SDK's generated method tool. This
facade class exposes exactly the generated set, so the two registration
paths never collide on a tool name and the client class itself keeps every
method for programmatic use.

One facade mixin class per domain, named ``VaultwardenServed<Domain>``, so
the SDK's domain derivation (longest common prefix of the owner class names,
then camel-to-snake) yields the same domain tags the generated surface has
today (``accounts``, ``ciphers``, ...). The methods are the real client's
functions — the SDK invokes them on the live client from ``get_client()`` —
so every declaration and ``__http_method__`` attribute travels with them.
"""

from __future__ import annotations

from ._effects import HAND_REGISTERED_ROUTES
from ._routes import ROUTES
from .api_client_operations import _DOMAIN_CLASSES

#: The served (generated) route methods per domain slug.
_SERVED_BY_DOMAIN: dict[str, list[str]] = {}
for _route in ROUTES:
    if _route.name not in HAND_REGISTERED_ROUTES:
        _SERVED_BY_DOMAIN.setdefault(_route.domain, []).append(_route.name)
del _route


def _build_domain_classes() -> tuple[type, ...]:
    """One facade mixin per domain, named for the SDK's domain derivation."""
    classes: list[type] = []
    for domain in sorted(_SERVED_BY_DOMAIN):
        class_name = "VaultwardenServed" + "".join(
            part.capitalize() for part in domain.split("_")
        )
        mixin = _DOMAIN_CLASSES[domain]
        namespace = {name: getattr(mixin, name) for name in _SERVED_BY_DOMAIN[domain]}
        classes.append(type(class_name, (), namespace))
    return tuple(classes)


_SERVED_MIXINS = _build_domain_classes()


class VaultwardenServedApi(*_SERVED_MIXINS):
    """The client surface the SDK expands into generated method tools.

    Only the routes that are NOT hand-registered appear here; the hand tools
    (``vaultwarden_mcp.mcp._closed_route_tools``) serve the rest under the
    same names. Never instantiate this class for I/O — the tool bodies call
    the real client from ``get_client()``.
    """
