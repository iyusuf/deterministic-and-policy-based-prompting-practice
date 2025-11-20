# import os
# from dotenv import load_dotenv
# from openai import OpenAI

# load_dotenv()
# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# client.py
"""
Reusable OpenAI client with SonicWall corporate SSL support.
Works even behind TLS inspection proxies.

You do NOT need to export SSL_CERT_FILE or REQUESTS_CA_BUNDLE.
"""

import os
import httpx
from dotenv import load_dotenv
from openai import OpenAI

# Load .env variables like OPENAI_API_KEY
load_dotenv()

# Default known SonicWall CA path (you discovered earlier)
# You can override via CORP_CA_PEM env var if needed.
CORPORATE_CA_PATH = os.getenv("CORP_CA_PEM", r"C:\certs\sonicwall.pem")

# Validate presence of CA file
if not os.path.exists(CORPORATE_CA_PATH):
    raise FileNotFoundError(
        f"\n❌ Corporate CA PEM not found at:\n"
        f"   {CORPORATE_CA_PATH}\n\n"
        f"Fix: Set CORP_CA_PEM env var or update CORPORATE_CA_PATH in client.py.\n"
    )

# Create httpx client with explicit SSL verification using corporate CA
httpx_client = httpx.Client(
    verify=CORPORATE_CA_PATH,
    trust_env=True,  # still respects HTTPS_PROXY, NO_PROXY if they exist
)

# Create OpenAI client with custom httpx transport
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    http_client=httpx_client,
)
