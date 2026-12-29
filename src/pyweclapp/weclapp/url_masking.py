"""Masks the query values of request URLs before they reach logs, errors or Rollbar.

Weclapp filters such as ``email-eq`` or ``zipcode-eq`` put customer data into the
query string. The entity name, the path and the filter names stay readable, only
the values are replaced.
"""

import re
from typing import Optional

import requests

QUERY_VALUE_MASK = "***"

# A query parameter "name=value" after "?" or "&". The value ends at the next
# parameter, at a fragment, at whitespace, at a quote or at ":", ",", "(" or ")"
# (requests encodes these in values), so the pattern also works on free text such
# as the repr of a urllib3 exception that quotes the URL.
_QUERY_VALUE_PATTERN = re.compile(r"([?&][^=&#\s'\"]+=)[^&#\s'\":,()]*")


def mask_query_values(text: str) -> str:
    """Replaces every query value in ``text`` with ``QUERY_VALUE_MASK``."""
    return _QUERY_VALUE_PATTERN.sub(rf"\g<1>{QUERY_VALUE_MASK}", text)


def masked_request_url(url: str, params: Optional[dict] = None) -> str:
    """Returns the URL as requests sends it, with ``params`` added and values masked."""
    prepared = requests.models.PreparedRequest()
    prepared.prepare_url(url, params)
    return mask_query_values(prepared.url)
