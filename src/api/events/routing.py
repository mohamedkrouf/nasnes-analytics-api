from fastapi import APIRouter, Depends, HTTPException, Query
from .models import (EventModel, 
                     EventListSchema, 
                     EventCreateSchema, 
                     get_utc_now,
                     EventBucketSchema
                     ) # changed from .schemas to models
from api.db.config import DATABASE_URL# for getting the EnvVariables(db url)
from api.db.session import get_session  
from sqlmodel import Session, select
# trying or testing timebucket
from sqlalchemy import case, func
from datetime import datetime, timedelta, timezone
from timescaledb.hyperfunctions import time_bucket
from typing import List

DEFAULT_LOOKUP_PAGES = [
        "/", "/about", "/pricing", "/contact", 
        "/blog", "/products", "/login", "/signup",
        "/dashboard", "/settings"
    ]

router = APIRouter()
# this router is like the app in main.py but its only for this small portion of the whole application(events)
#@router.get("/", response_model=EventListSchema) # adding the list data type validation
def read_events0(session:Session=Depends(get_session)):
    query = select(EventModel).order_by(EventModel.updated_at.desc()).limit(2) # i want the first 2 items only,
    #order by order them taking an order criteria, !!!!! u always want to have some kinda of limit 
    # executing it 
    results = session.exec(query).all() # .all() to get all the items in result
    return{
        #"items": [1,2,3]
        #"results": [{"id":1},{"id":2},{"id":3}]
        "results": results,
        "count": len(results) 
    }
    
    
# modified read_event for timebucket part or aggregated data    
@router.get("/", response_model=List[EventBucketSchema]) 
def read_events(
                duration:str = Query(default="1 day"),
                pages:List = Query(default=None),
                session:Session=Depends(get_session)
                ):
    bucket = time_bucket(duration, EventModel.time)
    Lookup_pages = pages if isinstance(pages, list) and len(pages) > 0 else DEFAULT_LOOKUP_PAGES
    os_case = case(
        (EventModel.user_agent.ilike('%windows%'), 'Windows'),
        (EventModel.user_agent.ilike('%macintosh%'), 'MacOS'),
        (EventModel.user_agent.ilike('%iphone%'), 'iOS'),
        (EventModel.user_agent.ilike('%android%'), 'Android'),
        (EventModel.user_agent.ilike('%linux%'), 'Linux'),
        else_='Other'
    ).label('operating_system')

    query = (
        select(
            bucket.label("bucket"),
            os_case,
            EventModel.page.label("page"),
            func.avg(EventModel.duration).label("avg_duration"),
            func.count().label("count") 
        )
        .where( 
            EventModel.page.in_(Lookup_pages)
        )
        .group_by(
            bucket,
            os_case,
            EventModel.page,
        )
        .order_by(
            bucket,
            os_case,
            EventModel.page,
        )
    )
    results = session.exec(query).fetchall()
    return results
    

@router.get("/{event_id}", response_model=EventModel) # injecting a param into the url
def get_event(event_id:int, session:Session=Depends(get_session)):#defining the type of the param so it takes nothing but int also
    # the return datatype
    query = select(EventModel).where(EventModel.id == event_id)
    result = session.exec(query).first() # like the first result not .all
    if not result :
        raise HTTPException(status_code=404, detail="item don't exist") # otherwise if u dont do like this u will get 500 server error
    return result
        


# a router for handling our post methode
#@router.post("/") # its the same route
#def create_event(data:dict = {}) -> EventModel:
        #"items": [1,2,3]
#        return data


@router.post("/", response_model=EventModel) # its the same route v2 just for naming (cause the first post is always executed for / route)
def create_event2(payload:EventCreateSchema, session:Session=Depends(get_session)) :
        data = payload.model_dump()
        # store stuff in my model
        obj = EventModel.model_validate(data) # validating it again
        session.add(obj)# preparing to add it 
        session.commit()# actually adding it 
        # if you want to do something with that object u need to refresh it before 
        session.refresh(obj)
        return obj
    
    
    
    

# creating put for updating data
#@router.put("/{event_id}") # updating the data
""" def update_event(event_id:int, payload:dict={}) -> EventModel:
    
    return{'id':event_id}

@router.put("/{event_id}", response_model=EventModel) # updating the data
def update_event2(event_id:int, payload:EventUpdateSchema, session:Session=Depends(get_session)):
    query = select(EventModel).where(EventModel.id == event_id)
    obj = session.exec(query).first() # like the first obj not .all
    if not obj :
        raise HTTPException(status_code=404, detail="item don't exist") # otherwise if u dont do like this u will get 500 server error
    data = payload.model_dump()
    # updating the data
    for k, v in data.items():
        setattr(obj, k, v)
    obj.updated_at = get_utc_now()
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj
 """

# creating delete methode
#@router.delete("/{event_id}") 
#def delete_event(event_id:int) -> EventSchema:    
#    return{'id':event_id}
