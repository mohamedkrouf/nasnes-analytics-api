import sqlmodel # db engine 
from .config import DATABASE_URL, DB_TIMEZONE
from sqlmodel import SQLModel, Session #SQLModel the class to intialize the db 
import timescaledb



if DATABASE_URL == "":
    raise NotImplementedError("DATABASE_URL needs to be set")
# create the engine
engine = timescaledb.create_engine(DATABASE_URL, timezone=DB_TIMEZONE) # changed from sqlmodel to timescaledb

def init_db():# initialize db
    print("creating database")
    SQLModel.metadata.create_all(engine) # connect to the db & make sure it has all the tables we created (EventSchema)
    #print("creating hypertables")
    #timescaledb.metadata.create_all(engine) # will look for all the TimescaleModels and create a hypertable from them
    
# session function, basically provides a db session so u can interact with the db, and then do some cleaning
# basically what yield does is called first a generator function when the func is called it gives a value to fast api or the consumer 
# of the generator, same time stops the func execution, and when the consumer finishes using the session here the func continue 
# execution mostly to do some clean up
def get_session():
    with Session(engine) as session : 
        yield session