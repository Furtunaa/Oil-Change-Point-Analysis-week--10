class DataLoadError(Exception):
    """Raised when data loading fails due to file access or read errors."""
    pass


class DataValidationError(Exception):
    """Raised when data structure, values, or type constraints are violated."""
    pass
