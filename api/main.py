
from fastapi import FastAPI
from api.routes import router

app = FastAPI(title="Solar Smart Grid API", version="1.0.0")

app.include_router(router)

@app.get("/")
def health_check():
    return {"status": "online", "system": "Solar Smart Grid Analytics"}

if __name__ == "__main__":
    import uvicorn
    # In a real scenario, this runs the server
    # For development, we might not run it directly here but via command line
    uvicorn.run(app, host="0.0.0.0", port=8000)
