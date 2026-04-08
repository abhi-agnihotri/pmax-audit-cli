"""Google Ads API authentication and client setup."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from google.ads.googleads.client import GoogleAdsClient

logger = logging.getLogger(__name__)

DEFAULT_CONFIG_PATH = Path.home() / "google-ads.yaml"

# Environment variable names for credential override
ENV_DEVELOPER_TOKEN = "GOOGLE_ADS_DEVELOPER_TOKEN"
ENV_CLIENT_ID = "GOOGLE_ADS_CLIENT_ID"
ENV_CLIENT_SECRET = "GOOGLE_ADS_CLIENT_SECRET"
ENV_REFRESH_TOKEN = "GOOGLE_ADS_REFRESH_TOKEN"
ENV_LOGIN_CUSTOMER_ID = "GOOGLE_ADS_LOGIN_CUSTOMER_ID"


class AuthError(Exception):
    """Raised when authentication fails."""


def get_client(config_path: Path | None = None) -> GoogleAdsClient:
    """Create and return a GoogleAdsClient.

    Tries environment variables first, then falls back to the YAML config file.
    """
    if _has_env_credentials():
        logger.info("Using credentials from environment variables")
        return _client_from_env()

    yaml_path = config_path or DEFAULT_CONFIG_PATH
    if not yaml_path.exists():
        raise AuthError(
            f"Config file not found at {yaml_path} and no environment variables set. "
            f"Run 'pmax-audit auth-check' for setup instructions."
        )

    logger.info("Using credentials from %s", yaml_path)
    try:
        return GoogleAdsClient.load_from_storage(str(yaml_path))
    except Exception as exc:
        raise AuthError(f"Failed to load credentials from {yaml_path}: {exc}") from exc


def verify_access(client: GoogleAdsClient, account_id: str) -> str:
    """Verify API access and return the account descriptive name.

    Raises AuthError if the account is inaccessible.
    """
    ga_service = client.get_service("GoogleAdsService")
    query = "SELECT customer.descriptive_name FROM customer LIMIT 1"

    clean_id = account_id.replace("-", "")
    try:
        response = ga_service.search(customer_id=clean_id, query=query)
        for row in response:
            return row.customer.descriptive_name
    except Exception as exc:
        raise AuthError(
            f"Cannot access account {account_id}: {exc}"
        ) from exc

    return f"Account {account_id}"


def _has_env_credentials() -> bool:
    """Check if all required environment variables are set."""
    required = [ENV_DEVELOPER_TOKEN, ENV_CLIENT_ID, ENV_CLIENT_SECRET, ENV_REFRESH_TOKEN]
    return all(os.environ.get(var) for var in required)


def _client_from_env() -> GoogleAdsClient:
    """Build a GoogleAdsClient from environment variables."""
    credentials = {
        "developer_token": os.environ[ENV_DEVELOPER_TOKEN],
        "client_id": os.environ[ENV_CLIENT_ID],
        "client_secret": os.environ[ENV_CLIENT_SECRET],
        "refresh_token": os.environ[ENV_REFRESH_TOKEN],
        "use_proto_plus": True,
    }

    login_customer_id = os.environ.get(ENV_LOGIN_CUSTOMER_ID)
    if login_customer_id:
        credentials["login_customer_id"] = login_customer_id.replace("-", "")

    try:
        return GoogleAdsClient.load_from_dict(credentials)
    except Exception as exc:
        raise AuthError(f"Failed to build client from environment variables: {exc}") from exc
