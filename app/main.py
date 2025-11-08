from fastapi import FastAPI
from .api.routes import events, tickets, discovery


app = FastAPI(title="Events API")


app.include_router(events.router)
app.include_router(tickets.router)
app.include_router(discovery.router)