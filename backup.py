from pathlib import Path
import sqlite3, datetime, os
source=Path(__file__).resolve().parent/os.environ.get('DATA_DIR','data')/'radar.sqlite'
if not source.is_file():raise SystemExit('Database not found. Start Shortlist first.')
target=source.with_name('backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.sqlite')
if target.exists():raise SystemExit('Try again in a second.')
with sqlite3.connect(source) as db, sqlite3.connect(target) as copy:
    db.backup(copy)
    if copy.execute('pragma integrity_check').fetchone()[0]!='ok':raise SystemExit('Integrity check failed')
print(target)
