from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
load_dotenv()

PSQL_URL = os.getenv("PSQL_URL")

engine = create_engine(PSQL_URL,echo=True)