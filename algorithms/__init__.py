"""
algorithms package — hash algorithm implementations.

Adding a new algorithm is a three-step process:
  1. Create a new module (e.g. sha512.py) that defines a class inheriting
     from HashAlgorithm and implementing name() and compute().
  2. Import the class here.
  3. Register the instance in registry.py.
"""

from algorithms.base import HashAlgorithm
from algorithms.md5 import MD5Algorithm
from algorithms.sha1 import SHA1Algorithm
from algorithms.sha256 import SHA256Algorithm
from algorithms.crc32 import CRC32Algorithm
from algorithms.registry import REGISTRY, get_algorithm, list_algorithms

__all__ = [
    "HashAlgorithm",
    "MD5Algorithm",
    "SHA1Algorithm",
    "SHA256Algorithm",
    "CRC32Algorithm",
    "REGISTRY",
    "get_algorithm",
    "list_algorithms",
]
