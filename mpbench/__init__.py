"""mpbench: benchmark schema v1 and loader for paired MRI-to-histology (and other multi-modal) datasets."""
from .schema import (REGISTRATION_STATUSES, DatasetManifest, PairRecord, SchemaError)
from .loader import Fold, Pair, iter_pairs, read_fold, read_metadata

__version__ = "0.1.0"
__all__ = ["REGISTRATION_STATUSES", "DatasetManifest", "PairRecord", "SchemaError", "Fold", "Pair", "iter_pairs", "read_fold", "read_metadata"]
