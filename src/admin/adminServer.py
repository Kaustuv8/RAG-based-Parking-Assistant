# # admin_server.py
# admin_server.py

from src.database.sqlDB import db
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime, timezone, timedelta
from src.agent.adminAgent import admin_graph

app = FastAPI()

pending_requests = []


class ApprovalRequest(BaseModel):
    request_id: int
    aadhar: str
    date_time: str
    vehicle: str
    vehicle_number: str


@app.post("/approval-request")
def receive_request(req: ApprovalRequest):

    # STORE REQUEST IN MEMORY
    pending_requests.append({
        "request_id": req.request_id,
        "aadhar": req.aadhar,
        "status": "pending",
        "vehicle_number": req.vehicle_number,
        "vehicle": req.vehicle,
        "data": req.model_dump(),
    })

    # INVOKE ADMIN AGENT
    result = admin_graph.invoke(req.model_dump())

    print("\nADMIN AGENT RESULT")
    print(result)

    # EXTRACT DECISION
    decision = result.get("approval_status", "").strip().lower()
    
    if decision not in ["yes", "y", "approved", "approve",
                        "no", "n", "rejected", "reject"]:

        raise HTTPException(
            status_code=400,
            detail="Invalid admin decision returned from admin agent"
        )

    # NORMALIZE STATUS
    status = (
        "approved"
        if decision in ["yes", "y", "approved", "approve"]
        else "rejected"
    )

    # CURRENT IST TIME
    IST = timezone(timedelta(hours=5, minutes=30))
    approval_time = str(datetime.now(IST))[:19]

    # UPDATE IN-MEMORY REQUEST
    for request in pending_requests:

        if request["request_id"] == req.request_id:

            request["status"] = status
            request["approval_time"] = approval_time

            break

    # UPDATE SQLITE DATABASE
    db.updatePendingRequest(
        request_id=req.request_id,
        status=status,
        approval_time=approval_time
    )

    return {
        "request_id": req.request_id,
        "status": status,
        "approval_time": approval_time
    }


@app.get("/pending")
def get_pending():
    return pending_requests


# from src.database.sqlDB import db
# from fastapi import FastAPI
# from pydantic import BaseModel
# import requests
# from datetime import datetime,timezone, timedelta
# from src.agent.adminAgent import admin_graph

# app = FastAPI()

# pending_requests = []

# class ApprovalRequest(BaseModel):
#     request_id: int
#     aadhar: str
#     date_time: str
#     vehicle: str
#     vehicle_number: str

# class AdminResponse(BaseModel):
#     request_id: int
#     decision: str



# @app.post("/approval-request")
# def receive_request(req: ApprovalRequest):

#     pending_requests.append({
#         "request_id": req.request_id,
#         "aadhar": req.aadhar,
#         "status": "pending",
#         "vehicle_number": req.vehicle_number,
#         "vehicle": req.vehicle,
#         "data": req,
#     })
#     result = admin_graph.invoke(req.model_dump())
#     print(result)

#     return {"message": "Request received"}


# @app.post("/approve")
# def approve_request(response: AdminResponse):

#     # FIND REQUEST
#     for request in pending_requests:

#         if request["request_id"] == response.request_id:

#             # UPDATE IN-MEMORY STATUS
#             request["status"] = "approved" if response.decision[0].lower() == 'y' else 'rejected'
#             IST = timezone(timedelta(hours=5, minutes=30))
#             now = datetime.now(IST)
#             now = str(now)[:19]
#             # UPDATE SQLITE DATABASE
#             db.updatePendingRequest(
#                 request_id=response.request_id,
#                 status=request["status"],
#                 approval_time= now
#             )


#             return {
#                 "message": f"Request {response.request_id} {response.decision}"
#             }

#     return {
#         "error": "Request not found"
#     }

# @app.get("/pending")
# def get_pending():
#     return pending_requests