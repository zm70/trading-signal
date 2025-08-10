"""
Custom exception classes for the Crypto Prediction App.
"""


class CryptoPredictionError(Exception):
    """Base exception for the application."""
    pass


class BinanceAPIError(CryptoPredictionError):
    """Raised when Binance API requests fail."""
    pass


class SymbolNotFoundError(CryptoPredictionError):
    """Raised when a cryptocurrency symbol is not found."""
    pass


class AnalysisError(CryptoPredictionError):
    """Raised when technical analysis fails."""
    pass


class ValidationError(CryptoPredictionError):
    """Raised when data validation fails."""
    pass


class ConfigurationError(CryptoPredictionError):
    """Raised when configuration is invalid."""
    pass
