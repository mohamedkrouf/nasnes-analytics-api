from typing import Optional
# from pydantic import BaseModel
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
import sqlmodel
# for converting to time series model
from timescaledb import TimescaleModel

def get_utc_now():
    return datetime.now(timezone.utc) # automatically timestamps each new event with the current time in UTC.
# for this timeseries data we tracking page visits
class EventModel(TimescaleModel, table=True): # swapped SQLModel with TimescaleModel 
    """ id: int | None = Field(default=None, primary_key=True) # from the docs """# TimescaleModel have its own definition of this 
    page: str = Field(index=True) # possible indexes(pages): /about, /contact, /pricing
    user_agent: Optional[str] = Field(default="", index=True) # browser
    ip_address: Optional[str] = Field(default="", index=True)
    referrer: Optional[str] = Field(default="", index=True)# coming from google or from where 
    session_id: Optional[str] = Field(index=True)
    duration: Optional[int] = Field(default=0) 
    
    """
    description:  Optional[str] = ""
    created_at: datetime = Field(
        default_factory=get_utc_now, #default_factory means "if no value is given, call this function to make one", if the func is 
        # declared with() it will only runs once when the app starts and each instance then will hold the same value, without it 
        # it runs everytime the model is created 
        sa_type=sqlmodel.DateTime(timezone=True),# define the type of the column as sqlalchemy datetime
        # timezone=True asks for the timezone-aware version
        nullable=False
    )  # TimescaleModel have its own definition of this 
    
      updated_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=sqlmodel.DateTime(timezone=True),
        nullable=False
    ) """
    __chunk_time_interval__="INTERVAL 1 day" # create a chunk every 1 day
    """   __drop_after__= "INTERVAL 3 days" # the created chunk is deleted 3 days after its creation(could be any time 1 month, 2 months ...) """
class EventCreateSchema(SQLModel): 
    page: str
    user_agent: Optional[str] = Field(default="", index=True) # browser
    ip_address: Optional[str] = Field(default="", index=True)
    referrer: Optional[str] = Field(default="", index=True)# coming from google or from where 
    session_id: Optional[str] = Field(index=True)
    duration: Optional[int] = Field(default=0) 
    """ description: Optional[str] = Field(default="") """
""" 
class EventUpdateSchema(SQLModel): 
    description: str """
    
class EventListSchema(SQLModel): 
   results: list[EventModel]
   count: int

# for the aggregated data
class EventBucketSchema(SQLModel):
    bucket: datetime
    page: str
    ua: Optional[str] = ""
    operating_system: Optional[str] = ""
    avg_duration: Optional[float] = 0.00
    count: int
