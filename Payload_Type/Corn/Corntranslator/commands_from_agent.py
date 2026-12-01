import ipaddress
from Corntranslator.config import *

def checkin(uuid, data) -> dict:
    datajson = {
        "action"          : "checkin",
        "uuid"            : uuid,
        "ips"             : ["127.0.0.1"],
        "os"              : "Windows",
        "user"            : "unknown",
        "host"            : "unknown",
        "pid"             : 0,
        "architecture"    : "x64",
        "domain"          : "unknown",
        "integrity_level" : 2,
        "external_ip"     : "127.0.0.1"
    }

    return datajson


def get_tasking(uuid, data) -> dict:
    
    taskCount = data[1]
    data = data[2:]
    
    fixedHeaderNext = 41  # 36 (UUID) + 1 (success) + 4 (uint32 size)


    datajson = {
                "action" : "get_tasking",
                "tasking_size" : taskCount
    }

    responses = []

    for i in range(taskCount):
        taskUUID = data[0:36]
        match data[36]:
            case 0x01:
                boolResult = "success"
            case 0x00:
                boolResult = "error"
            case _:
                boolResult = "error"
        size = int.from_bytes(data[37:41], 'little')  # uint32 LE

        endOfSize = fixedHeaderNext + size
        value = data[fixedHeaderNext:endOfSize]

        data = data[endOfSize:]

        responses.append(
            {
            "task_id"    : taskUUID.decode("utf-8"),
            "user_output": value.decode("utf-8", errors="replace"),
            "completed"  : True,
            "status"     : boolResult
            }
        )
        
    datajson["responses"] = responses
    
    return datajson

def dispatchAction(data, uuid) -> dict:
    # Mythic strips the UUID before calling the translator, so data[0] is the action byte.
    action = data[0]

    match action:
        case 0x01:
            datajson = checkin(uuid, data)
        case 0x02:
            datajson = get_tasking(uuid, data)
        case _:
            raise ValueError(f"unknown action: 0x{action:02x}")

    return datajson