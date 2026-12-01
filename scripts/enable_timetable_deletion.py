"""Upgrade the configured local schema without rebuilding its catalog."""
import json, os, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from dotenv import load_dotenv
import mysql.connector
from scripts.setup_db import statements

def main():
    load_dotenv(ROOT/'.env')
    cn=mysql.connector.connect(host=os.getenv('DB_HOST','127.0.0.1'),port=int(os.getenv('DB_PORT','3307')),user='root',password=json.loads((ROOT/'runtime/admin.json').read_text())['password'],database=os.environ['DB_NAME'])
    with cn.cursor() as cur:
        for sql in statements(ROOT/'sql/02_routines.sql'):
            match=re.match(r'CREATE TRIGGER (trg_entry_delete|trg_session_delete)\b',sql.strip())
            if match:
                cur.execute('DROP TRIGGER IF EXISTS '+match[1]);cur.execute(sql)
        for sql in statements(ROOT/'sql/03_catalog_guards.sql'):
            match=re.match(r'CREATE TRIGGER (\w+)',sql.strip())
            if match:
                cur.execute('DROP TRIGGER IF EXISTS '+match[1]);cur.execute(sql)
        cur.execute('DROP PROCEDURE IF EXISTS sp_delete_run')
        for sql in statements(ROOT/'sql/09_delete_timetable.sql'):cur.execute(sql)
    cn.commit();cn.close()
    print('Timetable deletion enabled in the configured database.')

if __name__=='__main__':main()
