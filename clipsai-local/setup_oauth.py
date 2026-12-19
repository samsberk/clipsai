import os
import json
from google_auth_oauthlib.flow import InstalledAppFlow
from pathlib import Path

# Scopes required for uploading to YouTube
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

def main():
    runtime_dir = Path(__file__).resolve().parent
    client_secrets_file = runtime_dir / 'client_secret.json'
    token_file = runtime_dir / 'youtube_token.json'

    if not client_secrets_file.exists():
        print(f"Error: {client_secrets_file} not found.")
        print("Please download your OAuth 2.0 Client ID JSON from Google Cloud Console")
        print("and save it as 'clipsai-local/client_secret.json'")
        return

    # Create the flow using the client secrets file
    flow = InstalledAppFlow.from_client_secrets_file(
        str(client_secrets_file),
        scopes=SCOPES
    )

    # Run the local server to handle the OAuth2 callback
    print("Opening browser for authentication...")
    print("Please select the YouTube channel you want to upload to.")
    credentials = flow.run_local_server(port=0)

    # Save the credentials for later use
    token_data = {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes
    }

    with open(token_file, 'w') as f:
        json.dump(token_data, f, indent=2)

    print(f"\nSuccess! Authentication token saved to {token_file}")
    print("You can now use youtube_uploader.py to upload clips.")

if __name__ == '__main__':
    main()
