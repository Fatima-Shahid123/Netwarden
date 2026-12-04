def ok(dt:None)->dict:
    return{"success":True,"data":dt,"error":None}

def fail(cd:int,msg:str,dtl=None)->dict:
    err={"code":cd,"message":msg}
    if dtl is not None:
        err["details"]=dtl
    return {"success":False,"data": None,"error": err}
