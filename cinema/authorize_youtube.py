"""Local only. Install google-auth-oauthlib, requests and GitHub CLI first."""
import json
import os
import subprocess
import sys
from google_auth_oauthlib.flow import InstalledAppFlow
from publish import youtube_token

def main():
    repo='RevanAI00/reaven-studio'
    subprocess.run(['gh','auth','status','--hostname','github.com'],check=True)
    flow=InstalledAppFlow.from_client_secrets_file(sys.argv[1],scopes=[
        'https://www.googleapis.com/auth/youtube.upload',
        'https://www.googleapis.com/auth/youtube.readonly'])
    credentials=flow.run_local_server(host='127.0.0.1',port=0,prompt='consent',
        access_type='offline',authorization_prompt_message='',timeout_seconds=300)
    if not credentials.refresh_token:
        raise SystemExit('Missing refresh token')
    payload=json.dumps({k:getattr(credentials,k) for k in ('client_id','client_secret','refresh_token')})
    os.environ['YOUTUBE_OAUTH_JSON']=payload
    youtube_token()
    del os.environ['YOUTUBE_OAUTH_JSON']
    subprocess.run(['gh','secret','set','YOUTUBE_OAUTH_JSON','--repo',repo],input=payload,text=True,check=True)

if __name__=='__main__':
    main()
