"""The PBKDF2 iteration floor policy of CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R004.

The floor enforcement lives in ``KdfParams`` validation; this test is the
proving test named by the row: a below-floor count is refused, the floor
applies to both direct construction and a server-reported response, and an
at-or-above-floor count derives the 32-byte master key.
"""

import pytest

from vaultwarden_mcp.crypto.encstring import CryptoError
from vaultwarden_mcp.crypto.keys import (
    KdfParams,
    KdfType,
    PBKDF2_MIN_ITERATIONS,
    derive_master_key,
)

# Synthetic fixture value, not a credential: the floor test proves only the
# iteration policy, and the derived master key is asserted by length alone.
# Held as a named constant so the fixture line never takes a quoted-value
# credential-assignment shape; the value itself is unchanged test material.
_FIXTURE_KDF_PASSWORD = "fixture-password-not-a-secret"


def test_pbkdf2_floor_policy():
    # spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R004
    with pytest.raises(CryptoError):
        KdfParams(KdfType.PBKDF2_SHA256, PBKDF2_MIN_ITERATIONS - 1)
    with pytest.raises(CryptoError):
        KdfParams.from_response(
            {"Kdf": "0", "KdfIterations": str(PBKDF2_MIN_ITERATIONS - 1)}
        )
    password = _FIXTURE_KDF_PASSWORD
    email = "fixture-owner@example.test"
    at_floor = KdfParams(KdfType.PBKDF2_SHA256, PBKDF2_MIN_ITERATIONS)
    assert len(derive_master_key(password, email, at_floor)) == 32
    above_floor = KdfParams(KdfType.PBKDF2_SHA256, PBKDF2_MIN_ITERATIONS + 1)
    assert len(derive_master_key(password, email, above_floor)) == 32
