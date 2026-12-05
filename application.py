from contextlib import asynccontextmanager
from fastapi import FastAPI

import models
from database import engine
from sqlalchemy.orm import Session
from routers import health, auth, post, topic
from schemas import ValidTopics

# Creates records if they do not exist
def seed_db(db_engine):
    with Session(db_engine) as db:
        try:
            # seed topics
            for topic in ValidTopics:
                existing_topic = (
                    db.query(models.Topic)
                    .filter(models.Topic.name == topic.value)
                    .first()
                )
                
                if existing_topic is None:
                    db.add(models.Topic(name= topic.value))
                    
            db.commit()
        finally:
            db.close()
    
def create_app(db_engine=engine):
    
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        models.Base.metadata.create_all(bind=db_engine)
        seed_db(db_engine)
        yield
        db_engine.dispose()

    app = FastAPI(lifespan=lifespan)
    
    app.include_router(health.router, prefix="")
    app.include_router(auth.router, prefix="/auth")
    app.include_router(post.router, prefix="/posts")
    app.include_router(topic.router, prefix="/topics")

    return app
