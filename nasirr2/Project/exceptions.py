class InventoryError(Exception):
    """Base exception class for all custom inventory-related domain errors."""
    def __init__(self, message: str = "An inventory error occurred."):
        super().__init__(message)
        self.message = message


class OutOfStockError(InventoryError):
    """Raised when attempting to remove or allocate more stock than is currently available."""
    def __init__(self, sku: str, requested: int, available: int):
        self.sku = sku
        self.requested = requested
        self.available = available
        super().__init__(
            f"Insufficient stock for SKU '{self.sku}'. Requested: {self.requested}, Available: {self.available}"
        )


class UnknownProductError(InventoryError):
    """Raised when a product SKU cannot be found in the product catalogue."""
    def __init__(self, sku: str):
        self.sku = sku
        super().__init__(f"Product SKU '{self.sku}' does not exist in the catalogue.")


class UnknownSupplierError(InventoryError):
    """Raised when a supplier code cannot be found in the system."""
    def __init__(self, supplier_code: str):
        self.supplier_code = supplier_code
        super().__init__(f"Supplier code '{self.supplier_code}' is not recognized.")


class ValidationError(InventoryError):
    """Raised when user input or data fields fail validation rules (e.g., negative amounts, bad dates)."""
    def __init__(self, field_name: str, value: any, reason: str):
        self.field_name = field_name
        self.value = value
        self.reason = reason
        super().__init__(f"Validation failed for '{self.field_name}' with value '{self.value}': {self.reason}")