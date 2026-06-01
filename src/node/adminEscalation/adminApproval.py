def adminApprovalNode(state):

    print("NEW RESERVATION REQUEST")
    print(state)

    decision = input("Approve/reject: ")

    return {
        "approval_status": decision    
    }