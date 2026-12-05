from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from typing import Annotated
from fastapi import Query

from datetime import datetime, timezone
import models
import schemas
from database import get_db
from security import get_current_user
from rules import is_post_live, user_is_author, user_wants_different_reaction
from clock import utc_now

router = APIRouter()

@router.post("/", response_model=schemas.PostResponse, status_code=201)
def create_post(
    post: schemas.PostCreate, 
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(get_current_user),
    now: datetime = Depends(utc_now)
    ):
    
    topics_to_add = []
    for topic in post.topics:
        existing_topic = (db.query(models.Topic)
            .filter(models.Topic.name == topic)
            .first()
        )
        
        if existing_topic is None:
            raise HTTPException(status_code=404, detail="Existing topic not found")
        
        topics_to_add.append(existing_topic)
        
    # Create new post
    new_post = models.Post(
        title= post.title,
        body= post.body,
        expires_at= post.expires_at,
        user= current_user,
        topics= topics_to_add,
        created_at= now
    )
    
    db.add(new_post)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Post not created")
    db.refresh(new_post)
    return new_post

@router.get("/", response_model=list[schemas.PostResponse])
def get_posts(posts_query: Annotated[schemas.PostQuery, Query()], db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user), now: datetime = Depends(utc_now)):
    posts = db.query(models.Post)
    
    if posts_query.topic is not None:
        posts = posts.filter(models.Post.topics.any(models.Topic.name == posts_query.topic))
        
    if posts_query.status is not None:
        if posts_query.status == schemas.PostStatus.Live:
            posts = posts.filter(now < models.Post.expires_at)
        else:
            posts = posts.filter(now >= models.Post.expires_at)
            
    return posts.all()

@router.get("/{post_id}", response_model=schemas.PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return post

@router.put("/{post_id}/reaction", response_model=schemas.PostResponse, status_code=200)
def react_to_post(post_id: int, reaction: schemas.PostReaction, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user), now: datetime = Depends(utc_now)):
    post = (db.query(models.Post)
        .filter(models.Post.id == post_id)
        .first()
        )
    
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    
    if user_is_author(post.user_id, current_user.id):
        raise HTTPException(status_code=403, detail="You cannot react to your own post")
    
    if not is_post_live(now, post.expires_at):
        raise HTTPException(status_code=409, detail="You cannot react to an expired post")

    existing_reaction = (
        db.query(models.UserPostReaction)
        .filter(models.UserPostReaction.post_id == post.id)
        .filter(models.UserPostReaction.user_id == current_user.id)
        .first()
    )
    
    # Does a reaction exist for this user and post?
    if existing_reaction is not None:
        # Is the new reaction different from the existing reaction?
        if user_wants_different_reaction(existing_reaction.reaction, reaction.value):
            existing_reaction.reaction = reaction.value
            db.add(existing_reaction)
        else:
            # Do nothing and return the post unchanged
            return post
    # Create a new reaction
    else:
        new_reaction = models.UserPostReaction(
            post_id= post.id,
            user_id= current_user.id,
            reaction= reaction.value,
            created_at= now
        )
        db.add(new_reaction)

    try:
        db.commit()     
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Reaction not saved")
    db.refresh(post)
    return post

@router.post("/{post_id}/comments", response_model=schemas.CommentResponse, status_code=201)
def create_comment(post_id: int, comment: schemas.CommentCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user), now: datetime = Depends(utc_now)):
    post = (db.query(models.Post)
        .filter(models.Post.id == post_id)
        .first()
        )
    
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    
    if not is_post_live(now, post.expires_at):
        raise HTTPException(status_code=409, detail="You cannot comment on an expired post")
    
    new_comment = models.Comment(
        post_id= post_id,
        user_id= current_user.id,
        body= comment.body,
        created_at= now
    )
    
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    return new_comment