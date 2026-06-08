'''Writen by mahadeva Date on 2024-06-01'''

from fastpi import FastAPI 

app = FastAPI()

# Import API routes to register them with the FastAPI app
from . import auth, users, products, orders  # noqa - This imports all route modules

@app.get("/")
async def root():
    return {"message": "Welcome to the ERP System API!"}

# app/api/employee.py

class EmployeeAPIView(APIView):
    pass