from pathlib import Path
import secrets
path = Path(__file__).with_name('.env')
if not path.exists():
    path.write_text(f'SECRET_KEY={secrets.token_hex(32)}\nPORT=5050\n')
    print('Created local .env (ignored by Git).')
else:
    print('Existing .env left unchanged.')
