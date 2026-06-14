from fastapi import FastAPI
from backend.database.models import Base, engine

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Causal Inference Trading API",
    description="API for the gamified Causal Inference Trading platform.",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Causal Inference Trading API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
