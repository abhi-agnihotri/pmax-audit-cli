# Authentication Setup

This guide walks through setting up Google Ads API access for `pmax-audit-cli`. You need three things: a Google Ads developer token, OAuth2 credentials, and a refresh token.

## Prerequisites

- A Google Ads account (or access to one via a Manager/MCC account)
- A Google Cloud Platform project
- Python 3.10+ installed

## Step 1: Get a Developer Token

1. Sign in to your Google Ads account at [ads.google.com](https://ads.google.com)
2. Go to **Tools & Settings** > **Setup** > **API Center**
3. If you don't see the API Center, you may need to request access
4. Apply for a developer token — for audit/read-only use, "Basic Access" is sufficient
5. Copy the developer token

See [Google's documentation](https://developers.google.com/google-ads/api/docs/get-started/dev-token) for details.

## Step 2: Create OAuth2 Credentials

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use an existing one)
3. Enable the **Google Ads API** for your project
4. Go to **APIs & Services** > **Credentials**
5. Click **Create Credentials** > **OAuth client ID**
6. Select **Desktop app** as the application type
7. Copy the **Client ID** and **Client Secret**

## Step 3: Generate a Refresh Token

Use the OAuth2 flow to generate a refresh token. Google provides a helper script:

```bash
pip install google-ads
python -c "
from google_ads.oauth2 import get_refresh_token
get_refresh_token()
"
```

Follow the prompts — it will open a browser for you to authorize access. Copy the refresh token it generates.

## Step 4: Create the Config File

Create `~/google-ads.yaml`:

```yaml
developer_token: YOUR_DEVELOPER_TOKEN
client_id: YOUR_CLIENT_ID
client_secret: YOUR_CLIENT_SECRET
refresh_token: YOUR_REFRESH_TOKEN
use_proto_plus: true
```

An example file is included at `examples/google-ads.yaml.example`.

## Step 5: Test Your Credentials

```bash
pmax-audit auth-check --account-id 123-456-7890
```

If successful, you'll see your account name printed.

## Using a Manager (MCC) Account

If you're accessing client accounts through a Manager account, add the `login_customer_id` to your config:

```yaml
developer_token: YOUR_DEVELOPER_TOKEN
client_id: YOUR_CLIENT_ID
client_secret: YOUR_CLIENT_SECRET
refresh_token: YOUR_REFRESH_TOKEN
login_customer_id: YOUR_MCC_ACCOUNT_ID
use_proto_plus: true
```

The `login_customer_id` should be the MCC account ID (no dashes). Then pass the client account ID to `--account-id` when running audits.

## Environment Variables (CI/CD)

For automated environments, set these instead of using a YAML file:

```bash
export GOOGLE_ADS_DEVELOPER_TOKEN=your_token
export GOOGLE_ADS_CLIENT_ID=your_client_id
export GOOGLE_ADS_CLIENT_SECRET=your_client_secret
export GOOGLE_ADS_REFRESH_TOKEN=your_refresh_token
export GOOGLE_ADS_LOGIN_CUSTOMER_ID=your_mcc_id  # optional
```

The tool automatically detects and uses environment variables when all required variables are set.

## Troubleshooting

**"Developer token is not approved"** — Your token may still be pending approval. Basic access is usually approved within a few days.

**"The customer account can't be accessed"** — Make sure you're using the correct account ID and that your credentials have access to that account.

**"Invalid OAuth2 credentials"** — Your refresh token may have expired. Regenerate it using Step 3.

**"login_customer_id is required"** — You're accessing a client account through an MCC. Add your MCC account ID as `login_customer_id`.
