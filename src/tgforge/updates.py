"""Update kinds: the ``UpdateKind`` names, kind → payload type, and ``update_kind_payload`` (DEC-019, DEC-033).

The names are defined in the generated ``tgforge._generated.updates`` and re-exported here unchanged.
"""

from tgforge._generated import updates as _updates
from tgforge._generated.updates import *  # noqa: F403

__all__: list[str] = []
__all__ += _updates.__all__
