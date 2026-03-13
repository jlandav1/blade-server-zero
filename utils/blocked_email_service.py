from models import block_email_value, is_email_blocked, get_all_blocked_emails
from typing import Dict, Union, List

def block_email(email: str) -> Dict[str, Union[bool, str]]:
    if is_email_blocked(email):
        return {
            "success": False,
            "message": f"{email} is already blocked."
        }

    try:
        result = block_email_value(email)
        if result:
            return {"success": True, "message": f"{email} has been successfully blocked."}
        else:
            return {"success": False, "message": f"{email} could not be blocked."}
    except Exception as e:
        return {"success": False, "message": str(e)}

def get_blocked_email_list() -> List[Dict[str, str]]:
    return [{"email": entry.value} for entry in get_all_blocked_emails()]

