from typing import Optional
from pydantic import BaseModel

"""
id 
path
description

"""
""" 
class EventSchema(BaseModel): 
    # design how the event is gonna be returned 
    id: int
    page: Optional[str] = "" # make this field optional, defaul value is necessary
    description:  Optional[str] = ""
    
class EventListSchema(BaseModel): 
    # design how the event is gonna be returned 
    results: list[EventSchema] # basically a dict here 
    
class EventCreateSchema(BaseModel): 
    page: str


class EventUpdateSchema(BaseModel): 
    description: str

 """