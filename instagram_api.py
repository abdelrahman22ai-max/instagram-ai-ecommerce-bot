# instagram_api.py
# -------------------------------------------------------------------
# Handles all communication with Meta's Instagram Graph API.
# Uses the `requests` library only (no unofficial SDKs).
#
# Supported operations:
#   - Send a Direct Message (DM) to a user
#   - Reply to a comment on a post
#   - Create a media container (for publishing posts)
#   - Publish a previously created media container
# -------------------------------------------------------------------

from typing import Optional

import requests
import config


class InstagramAPI:
    """
    A simple wrapper around the Meta Instagram Graph API.
    All methods return a dict with keys: ok (bool), data or error.
    """

    def __init__(self):
        # Load configuration from config.py (which reads from .env)
        self.access_token = config.ACCESS_TOKEN
        self.version      = config.GRAPH_API_VERSION
        self.account_id   = config.INSTAGRAM_ACCOUNT_ID
        self.page_id      = config.PAGE_ID

        # Base URL for all Graph API calls
        self.base_url = f"https://graph.facebook.com/{self.version}"

    def _check_token(self) -> Optional[dict]:
        """
        Helper to verify the access token is present.
        Returns an error dict if missing, None if OK.
        """
        if not self.access_token:
            return {"ok": False, "error": "Missing access token. Please set ACCESS_TOKEN in your .env file."}
        return None

    def send_dm(self, recipient_id: str, text: str) -> dict:
        """
        Send a Direct Message to an Instagram user.

        Endpoint:
            POST https://graph.facebook.com/{version}/{instagram_account_id}/messages

        Args:
            recipient_id (str): The Instagram-scoped user ID of the recipient.
            text         (str): The message text to send.

        Returns:
            dict: {"ok": True, "data": {...}} on success
                  {"ok": False, "error": "..."} on failure
        """
        # Check for missing token first
        err = self._check_token()
        if err:
            return err

        if not self.account_id:
            return {"ok": False, "error": "Missing INSTAGRAM_ACCOUNT_ID in .env file."}

        url = f"{self.base_url}/{self.account_id}/messages"

        # Build the payload according to Meta's Messenger API format
        payload = {
            "recipient": {"id": recipient_id},
            "message":   {"text": text},
            "access_token": self.access_token,
        }

        try:
            response = requests.post(url, json=payload, timeout=10)
            data = response.json()

            if response.status_code == 200:
                return {"ok": True, "data": data}
            else:
                return {
                    "ok": False,
                    "status_code": response.status_code,
                    "error": data.get("error", {}).get("message", response.text),
                }
        except requests.exceptions.RequestException as e:
            # Network-level error (timeout, DNS failure, etc.)
            return {"ok": False, "error": f"Request failed: {str(e)}"}

    def reply_to_comment(self, comment_id: str, text: str) -> dict:
        """
        Reply to a specific Instagram comment on a post.

        Endpoint:
            POST https://graph.facebook.com/{version}/{comment_id}/replies

        Args:
            comment_id (str): The ID of the Instagram comment to reply to.
            text       (str): The reply text.

        Returns:
            dict: {"ok": True, "data": {...}} on success
                  {"ok": False, "error": "..."} on failure
        """
        err = self._check_token()
        if err:
            return err

        url = f"{self.base_url}/{comment_id}/replies"

        payload = {
            "message":      text,
            "access_token": self.access_token,
        }

        try:
            response = requests.post(url, data=payload, timeout=10)
            data = response.json()

            if response.status_code == 200:
                return {"ok": True, "data": data}
            else:
                return {
                    "ok": False,
                    "status_code": response.status_code,
                    "error": data.get("error", {}).get("message", response.text),
                }
        except requests.exceptions.RequestException as e:
            return {"ok": False, "error": f"Request failed: {str(e)}"}

    def create_media_container(self, image_url: str, caption: str) -> dict:
        """
        Step 1 of publishing a post: Create a media container.
        The returned creation_id is used in publish_media().

        Endpoint:
            POST https://graph.facebook.com/{version}/{instagram_account_id}/media

        Args:
            image_url (str): A publicly accessible URL for the image.
            caption   (str): The caption text for the post.

        Returns:
            dict: {"ok": True, "creation_id": "..."} on success
                  {"ok": False, "error": "..."} on failure
        """
        err = self._check_token()
        if err:
            return err

        if not self.account_id:
            return {"ok": False, "error": "Missing INSTAGRAM_ACCOUNT_ID in .env file."}

        url = f"{self.base_url}/{self.account_id}/media"

        payload = {
            "image_url":    image_url,
            "caption":      caption,
            "access_token": self.access_token,
        }

        try:
            response = requests.post(url, data=payload, timeout=10)
            data = response.json()

            if response.status_code == 200 and "id" in data:
                return {"ok": True, "creation_id": data["id"]}
            else:
                return {
                    "ok": False,
                    "status_code": response.status_code,
                    "error": data.get("error", {}).get("message", response.text),
                }
        except requests.exceptions.RequestException as e:
            return {"ok": False, "error": f"Request failed: {str(e)}"}

    def publish_media(self, creation_id: str) -> dict:
        """
        Step 2 of publishing a post: Publish the media container created above.

        Endpoint:
            POST https://graph.facebook.com/{version}/{instagram_account_id}/media_publish

        Args:
            creation_id (str): The ID returned by create_media_container().

        Returns:
            dict: {"ok": True, "data": {...}} on success
                  {"ok": False, "error": "..."} on failure
        """
        err = self._check_token()
        if err:
            return err

        if not self.account_id:
            return {"ok": False, "error": "Missing INSTAGRAM_ACCOUNT_ID in .env file."}

        url = f"{self.base_url}/{self.account_id}/media_publish"

        payload = {
            "creation_id":  creation_id,
            "access_token": self.access_token,
        }

        try:
            response = requests.post(url, data=payload, timeout=10)
            data = response.json()

            if response.status_code == 200:
                return {"ok": True, "data": data}
            else:
                return {
                    "ok": False,
                    "status_code": response.status_code,
                    "error": data.get("error", {}).get("message", response.text),
                }
        except requests.exceptions.RequestException as e:
            return {"ok": False, "error": f"Request failed: {str(e)}"}
