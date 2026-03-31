#!/usr/bin/env python3
"""
DocuSign contract signing integration.
Sends a simple contract document to a recipient for their signature.
"""

import os
import json
import base64
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DOCUSIGN_ACCESS_TOKEN = os.getenv("DOCUSIGN_ACCESS_TOKEN")
DOCUSIGN_ACCOUNT_ID = os.getenv("DOCUSIGN_ACCOUNT_ID")
SIGNER_EMAIL = os.getenv("SIGNER_EMAIL")
SIGNER_NAME = os.getenv("SIGNER_NAME")

# DocuSign API base URL (using demo/sandbox environment)
DOCUSIGN_BASE_URL = "https://demo.docusign.net/restapi"


def create_contract_document():
    """Create a simple contract document in base64 format."""
    contract_text = """
    CONTRACT AGREEMENT

    This Agreement is entered into as of the date of signature.

    1. TERMS
    The parties agree to the following terms and conditions as outlined in this agreement.

    2. CONFIDENTIALITY
    Each party agrees to maintain the confidentiality of any proprietary information shared.

    3. TERM
    This agreement shall remain in effect for a period of one (1) year from the date of execution.

    4. SIGNATURES
    The parties hereby sign this agreement in acknowledgment of their understanding and acceptance
    of the terms outlined above.

    ___________________________              Date: ______________
    Signature


    ___________________________
    Printed Name
    """.strip()

    # Convert to base64
    doc_bytes = contract_text.encode("utf-8")
    doc_b64 = base64.b64encode(doc_bytes).decode("utf-8")
    return doc_b64, "contract.txt"


def send_envelope_for_signature():
    """Send a document envelope for signature via DocuSign."""

    if not DOCUSIGN_ACCESS_TOKEN:
        print("Error: DOCUSIGN_ACCESS_TOKEN not found in environment")
        return None

    if not DOCUSIGN_ACCOUNT_ID:
        print("Error: DOCUSIGN_ACCOUNT_ID not found in environment")
        return None

    doc_b64, doc_name = create_contract_document()

    # Prepare the envelope definition
    envelope_definition = {
        "emailSubject": "Please sign this contract",
        "emailBlurb": "Please review and sign this contract document.",
        "documents": [
            {
                "documentBase64": doc_b64,
                "name": doc_name,
                "fileExtension": "txt",
                "documentId": "1"
            }
        ],
        "recipients": {
            "signers": [
                {
                    "email": SIGNER_EMAIL,
                    "name": SIGNER_NAME,
                    "recipientId": "1",
                    "routingOrder": "1",
                    "tabs": {
                        "signHereTabs": [
                            {
                                "documentId": "1",
                                "pageNumber": "1",
                                "xPosition": "100",
                                "yPosition": "300"
                            }
                        ]
                    }
                }
            ]
        },
        "status": "sent"
    }

    # Send the request to DocuSign API
    headers = {
        "Authorization": f"Bearer {DOCUSIGN_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    url = f"{DOCUSIGN_BASE_URL}/v2.1/accounts/{DOCUSIGN_ACCOUNT_ID}/envelopes"

    try:
        response = requests.post(url, json=envelope_definition, headers=headers, timeout=10)

        if response.status_code == 201:
            result = response.json()
            envelope_id = result.get("envelopeId")
            print(f"Success! Envelope ID: {envelope_id}")
            return envelope_id
        else:
            print(f"Error: {response.status_code}")
            print(f"Response: {response.text}")

            # Parse error details if available
            try:
                error_data = response.json()
                if "errorCode" in error_data:
                    print(f"Error Code: {error_data['errorCode']}")
                if "message" in error_data:
                    print(f"Message: {error_data['message']}")
            except:
                pass

            return None
    except requests.exceptions.ConnectionError as e:
        print(f"Connection Error: Unable to reach DocuSign API at {url}")
        print(f"Details: {e}")
        return None
    except requests.exceptions.Timeout:
        print("Error: Request to DocuSign API timed out")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None


if __name__ == "__main__":
    print("Sending contract for signature via DocuSign...")
    print(f"Account ID: {DOCUSIGN_ACCOUNT_ID}")
    print(f"Signer Email: {SIGNER_EMAIL}")
    print(f"Signer Name: {SIGNER_NAME}")
    print()

    envelope_id = send_envelope_for_signature()

    if envelope_id:
        print(f"\nDocument sent successfully!")
        print(f"Envelope ID: {envelope_id}")
    else:
        print("\nFailed to send document.")
