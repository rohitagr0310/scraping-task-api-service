"""Utility functions for formatting validation errors into user-friendly messages."""

from typing import List, Dict, Any


def format_validation_errors(errors: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """
    Format Pydantic validation errors into user-friendly messages.

    Args:
        errors: List of Pydantic validation error dictionaries

    Returns:
        List of formatted error dictionaries with 'field' and 'message' keys
    """
    formatted_errors = []

    for error in errors:
        # Extract field name from location
        loc = error.get("loc", [])
        # Skip 'body' prefix if present and get the actual field name
        field_path = [str(item) for item in loc if item != "body"]
        field = ".".join(field_path) if field_path else "unknown"

        # Get error type and message
        error_type = error.get("type", "")
        error_msg = error.get("msg", "Invalid value")
        ctx = error.get("ctx", {})

        # Create user-friendly message based on error type
        message = _create_friendly_message(error_type, error_msg, ctx, field)

        formatted_errors.append({"field": field, "message": message})

    return formatted_errors


def _create_friendly_message(
    error_type: str, error_msg: str, ctx: Dict[str, Any], field: str
) -> str:
    """
    Create a user-friendly error message based on the error type.

    Args:
        error_type: Type of validation error
        error_msg: Original error message
        ctx: Context dictionary with additional error details
        field: Field name that failed validation

    Returns:
        User-friendly error message
    """
    # Map error types to friendly messages
    if error_type == "string_too_short":
        min_length = ctx.get("min_length", 1)
        if min_length == 1:
            return f"{field.capitalize()} is required and cannot be empty"
        return f"{field.capitalize()} must be at least {min_length} characters long"

    elif error_type == "string_too_long":
        max_length = ctx.get("max_length")
        return f"{field.capitalize()} must be at most {max_length} characters long"

    elif error_type == "missing":
        return f"{field.capitalize()} is required"

    elif error_type == "value_error":
        return f"{field.capitalize()} has an invalid value"

    elif error_type in ["string_type", "int_type", "bool_type", "float_type"]:
        expected_type = error_type.replace("_type", "").capitalize()
        return f"{field.capitalize()} must be a valid {expected_type}"

    elif error_type == "enum":
        permitted = ctx.get("expected", "")
        return f"{field.capitalize()} must be one of: {permitted}"

    elif error_type in ["greater_than", "greater_than_equal"]:
        limit = ctx.get("gt") or ctx.get("ge")
        return f"{field.capitalize()} must be greater than or equal to {limit}"

    elif error_type in ["less_than", "less_than_equal"]:
        limit = ctx.get("lt") or ctx.get("le")
        return f"{field.capitalize()} must be less than or equal to {limit}"

    elif error_type == "string_pattern_mismatch":
        return f"{field.capitalize()} format is invalid"

    elif error_type == "url_parsing":
        return f"{field.capitalize()} must be a valid URL"

    elif error_type == "json_invalid":
        return f"{field.capitalize()} must be valid JSON"

    elif error_type == "model_type":
        return f"{field.capitalize()} has invalid structure"

    # Default to a cleaned-up version of the original message
    else:
        clean_msg = error_msg.replace("Value error, ", "").replace(
            "Assertion failed, ", ""
        )
        return clean_msg if clean_msg else f"{field.capitalize()} is invalid"
