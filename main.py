from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List, Optional
from sqlalchemy.orm import Session
from uuid import uuid4

import models
from database import engine, get_db

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_root():
    return FileResponse('static/index.html')

@app.post("/users", response_model=models.User, status_code=status.HTTP_201_CREATED)
def create_user(user: models.UserCreate, db: Session = Depends(get_db)):
    # Check if email already exists
    db_user = db.query(models.UserDB).filter(models.UserDB.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = models.UserDB(id=str(uuid4()), **user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.get("/users/{user_id}", response_model=models.User)
def read_user(user_id: str, db: Session = Depends(get_db)):
    user = db.query(models.UserDB).filter(models.UserDB.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.get("/users", response_model=List[models.User])
def read_users(search: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.UserDB)
    if search:
        search_lower = search.lower()
        users = query.all() # Fetch all to filter in Python for simplicity with SQLite or construct complex query
        # For better performance with SQL, use ILIKE or similar, but SQLite has limitations with lower()
        # Here is a simple implementation:
        return [
            user for user in users
            if search_lower in user.name.lower() or
               search_lower in user.email.lower() or
               search_lower in str(user.age)
        ]
    return query.all()

@app.put("/users/{user_id}", response_model=models.User)
def update_user(user_id: str, user_update: models.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.UserDB).filter(models.UserDB.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check email uniqueness if email is being updated
    existing_user = db.query(models.UserDB).filter(models.UserDB.email == user_update.email).first()
    if existing_user and existing_user.id != user_id:
             raise HTTPException(status_code=400, detail="Email already registered")

    for key, value in user_update.model_dump().items():
        setattr(db_user, key, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: str, db: Session = Depends(get_db)):
    db_user = db.query(models.UserDB).filter(models.UserDB.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(db_user)
    db.commit()

# Removed the standalone uvicorn run to allow running with `uvicorn main:app --reload`
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
