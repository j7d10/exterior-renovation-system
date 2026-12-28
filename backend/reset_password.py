import sys,secrets,getpass
from sqlalchemy.orm import Session
from app.database import db
from app.models import User
from app.routes.auth import digest
with Session(db) as s:
    u=s.get(User,sys.argv[1]) if len(sys.argv)>1 else None
    if not u: sys.exit("Usage: python reset_password.py NAME. Users: "+", ".join(x.id for x in s.query(User)))
    pw=getpass.getpass("New password (8+ characters): ")
    if len(pw)<8: sys.exit("Too short.")
    u.salt=secrets.token_hex(16); u.hash=digest(pw,u.salt); u.token=secrets.token_hex(32); s.commit(); print("Password changed.")
