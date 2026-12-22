"""Create local configuration without printing or overwriting passwords."""
import getpass,secrets,os
from pathlib import Path
path=Path(__file__).resolve().parent/'.env'
if path.exists():raise SystemExit('Existing .env preserved. Edit that file to change settings.')
pw=getpass.getpass('Choose a dashboard password (12+ letters/digits) or press Enter to generate: ')
if not pw:
    pw=secrets.token_urlsafe(20)
    print('Save this dashboard password in your password manager:',pw)
elif not pw.isascii() or not pw.isalnum() or len(pw)<12:
    raise SystemExit('Use at least 12 ASCII letters/digits or choose automatic generation.')
pairs={'APP_PASSWORD':pw}
if input('Enable email here via SMTP STARTTLS? [y/N] ').lower()=='y':
    for k in ['SMTP_HOST','SMTP_USER','SMTP_PASSWORD','MAIL_TO']:
        value=(getpass.getpass if k=='SMTP_PASSWORD' else input)(k+': ').strip()
        if not value or any(c in value for c in '$#\r\n') or value.startswith(('"',"'")):
            raise SystemExit('Missing or unsupported value. Configure manually using .env.example.')
        pairs[k]=value
with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf8') as out:
    for k,v in pairs.items():out.write(k+'='+v+'\n')
print('Saved .env. Login name: owner. Restart the service to load changes.')
