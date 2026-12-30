from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
import os
from models import SubmitQuery
from client import generate_answer
from schema import Answer


app= FastAPI(
    title="RAG_Chat_Bot",
    version="v1",
    description="making a rag chatbot to help users"
)

@app.post("/ask", response_model=Answer)
async def create_query(req : SubmitQuery):
    result = generate_answer(req.text, mode=req.mode)
    return result

@app.get("/profile/{userid}/comments")
def profile(userid:int= None, commentid:int=None):
    return(f"user id {userid} and comment id{commentid}")


@app.get("/we-up-gng")
async def health():
    return {"status": "we up gang, good to go."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)


