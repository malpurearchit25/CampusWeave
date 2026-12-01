"""Create an expanded synthetic demo in a new database, preserving the old one."""
import argparse, json, os, sys
from datetime import datetime
from pathlib import Path
import mysql.connector

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.setup_db import install
from dotenv import load_dotenv

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--activate',action='store_true')
    args=parser.parse_args()
    load_dotenv(ROOT/'.env')
    name='campusweave_review_'+datetime.now().strftime('%Y%m%d_%H%M%S')
    cn=mysql.connector.connect(host=os.getenv('DB_HOST','127.0.0.1'),port=int(os.getenv('DB_PORT','3307')),user='root',password=json.loads((ROOT/'runtime/admin.json').read_text())['password'])
    install(cn,name)
    with cn.cursor() as cur:
        cur.execute('DELETE FROM course_offerings')
        cur.execute('DELETE FROM divisions')
        # Additional fictional faculty; existing six faculty are reused too.
        names=['Meera Shah','Vivek Kale','Anita Jadhav','Nikhil Pawar','Pooja Shinde','Amit Bhosale','Ritu Naik']
        for i,person in enumerate(names,7):
            cur.execute('INSERT INTO faculty(faculty_code,faculty_name,department_id,designation,max_weekly_hours) VALUES(%s,%s,1,%s,18)',(f'F{i:03}',person,'Assistant Professor'))
        for i in range(104,108):
            cur.execute('INSERT INTO rooms(room_code,room_name,room_type,capacity) VALUES(%s,%s,%s,70)',(f'A{i}',f'Classroom A-{i}','CLASSROOM'))
        for i in (3,4):
            cur.execute('INSERT INTO rooms(room_code,room_name,room_type,capacity) VALUES(%s,%s,%s,65)',(f'LAB{i}',f'Computer Lab {i}','COMPUTER_LAB'))
        cur.execute('SELECT course_id,course_code FROM courses')
        courses={code:cid for cid,code in cur.fetchall()}
        for index,label in enumerate(['SY-A','SY-B','SY-C','SY-D','SY-E','TY-A','TY-B','TY-C']):
            sy=index<5
            cur.execute('INSERT INTO divisions(division_name,department_id,academic_year,semester,student_count) VALUES(%s,1,%s,%s,%s)',(label,'2026-27',3 if sy else 5,[60,55,58,56,60,58,55,60][index]))
            division=cur.lastrowid
            assignments=([('DBMS',index*2+1,3),('MATH',index*2+1,3),('DBMSL',index*2+1,1),('DSA',index*2+2,3),('OS',index*2+2,3),('PYLAB',index*2+2,1)] if sy else [('CN',index+6,3),('SE',index+6,2),('DSA',index+6,3),('OS',index+6,3)])
            for code,faculty,weekly in assignments:
                cur.execute('INSERT IGNORE INTO faculty_courses(faculty_id,course_id) VALUES(%s,%s)',(faculty,courses[code]))
                cur.execute('INSERT INTO course_offerings(division_id,course_id,faculty_id,sessions_per_week) VALUES(%s,%s,%s,%s)',(division,courses[code],faculty,weekly))
        app_user=os.getenv('DB_USER','campus_app')
        # Grant the existing local app account access to this new schema only.
        cur.execute('GRANT SELECT,INSERT,UPDATE,DELETE,EXECUTE ON `'+name+"`.* TO %s@'127.0.0.1'",(app_user,))
    cn.commit();cn.close()
    if args.activate:
        config=ROOT/'.env'
        previous=config.read_text()
        backup=ROOT/'work'/('env_before_'+name+'.txt')
        backup.write_text(previous)
        config.write_text('\n'.join('DB_NAME='+name if line.startswith('DB_NAME=') else line for line in previous.splitlines())+'\n')
    print(json.dumps({'database':name,'activated':args.activate,'divisions':8,'faculty':13,'offerings':42,'classrooms':8,'computer_labs':4,'synthetic':True}))

if __name__=='__main__':main()
