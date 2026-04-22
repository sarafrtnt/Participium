from __future__ import annotations

from participium.core.security import verify_password

@pytest.fixture
def function_hash(password: str) -> str:
   fix_hash = hash(password)
   return fix_hash

import pytest
@pytest.mark.parametrize(
    "password, password_hash, expected",
    [   # Equivalence classes
        ("esempiopassw", function_hash("esempiopassw"), True),
        ("passerrata", function_hash("esempiopassw"), False),
        # Boundary = password
        #(None, hash(""), False),
        # Boundary = password_hash
        #("", None, False),
    ],
)

def test_verify_password(password, password_hash, expected):
    assert verify_password(password, password_hash) == expected

#devo fare i test sui tipi?
