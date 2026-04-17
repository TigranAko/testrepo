from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="Todo List API", version="1.0.0")

class TodoItem(BaseModel):
    id: Optional[int] = None
    title: str
    description: Optional[str] = None
    completed: bool = False
    created_at: Optional[datetime] = None

todos: List[TodoItem] = []
next_id = 1

@app.get("/", tags=["root"])
async def root():
    return {"message": "Welcome to Todo List API"}

@app.get("/todos", tags=["todos"], response_model=List[TodoItem])
async def get_todos(completed: Optional[bool] = None):
    if completed is None:
        return todos
    return [todo for todo in todos if todo.completed == completed]

@app.get("/todos/{todo_id}", tags=["todos"], response_model=TodoItem)
async def get_todo(todo_id: int):
    for todo in todos:
        if todo.id == todo_id:
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")

@app.post("/todos", tags=["todos"], response_model=TodoItem)
async def create_todo(todo: TodoItem):
    global next_id
    todo.id = next_id
    todo.created_at = datetime.now()
    todos.append(todo)
    next_id += 1
    return todo

@app.put("/todos/{todo_id}", tags=["todos"], response_model=TodoItem)
async def update_todo(todo_id: int, todo_update: TodoItem):
    for i, todo in enumerate(todos):
        if todo.id == todo_id:
            todo_update.id = todo_id
            todo_update.created_at = todo.created_at
            todos[i] = todo_update
            return todo_update
    raise HTTPException(status_code=404, detail="Todo not found")

@app.delete("/todos/{todo_id}", tags=["todos"])
async def delete_todo(todo_id: int):
    global todos
    original_length = len(todos)
    todos = [todo for todo in todos if todo.id != todo_id]
    if len(todos) == original_length:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"message": "Todo deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)