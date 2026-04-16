"""Hash algorithm definitions and registry (Strategy / Plugin pattern)."""

from algorithms.base import HashAlgorithm
from algorithms.crc32 import CRC32Algorithm
from algorithms.md5 import MD5Algorithm
from algorithms.registry import AlgorithmRegistry
from algorithms.sha1 import SHA1Algorithm
from algorithms.sha256 import SHA256Algorithm
from algorithms.sha3_256 import SHA3_256Algorithm
from algorithms.sha512 import SHA512Algorithm


def create_default_registry() -> AlgorithmRegistry:
    """Build the default registry with all built-in algorithms."""
    registry = AlgorithmRegistry()
    registry.register(MD5Algorithm())
    registry.register(SHA1Algorithm())
    registry.register(SHA256Algorithm())
    registry.register(SHA512Algorithm())
    registry.register(SHA3_256Algorithm())
    registry.register(CRC32Algorithm())
    return registry


__all__ = [
    "HashAlgorithm",
    "MD5Algorithm",
    "SHA1Algorithm",
    "SHA256Algorithm",
    "SHA512Algorithm",
    "SHA3_256Algorithm",
    "CRC32Algorithm",
    "AlgorithmRegistry",
    "create_default_registry",
]
