from holehe.core import *
from holehe.localuseragent import *


async def batabd(email, client, out):
    name = "batabd"
    domain = "batabd.com"
    method = "password recovery"
    frequent_rate_limit = False

    headers = {
        'User-Agent': random.choice(ua["browsers"]["chrome"]),
        'Accept': 'application/json, text/javascript, */*; q=0.01',
        'Accept-Language': 'en-US;q=0.5,en;q=0.3',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.batabd.com',
        'Referer': 'https://www.batabd.com/account/login',
        'Connection': 'keep-alive',
    }

    # Silent pre-check used by the site's own forgot-password form: it asks
    # whether the account exists BEFORE the reset email/SMS step, which this
    # module never calls.
    data = {
        'StoreName': 'batabd.myshopify.com',
        'EasyId': email,
        'CountryCode': '880',
    }

    req = await client.post(
        'https://www.batabd.com/apps/ez/api/GetEasyCustomerDetails',
        headers=headers,
        data=data,
        timeout=60,
    )
    if req.status_code == 200:
        try:
            result = json.loads(req.text)
        except Exception:
            result = {}
        if result.get("EcommerceCustomer"):
            exists = True
        elif result.get("ReturnCode") == 253 or "does not exists" in str(
            result.get("ReturnMessage", "")
        ):
            exists = False
        else:
            out.append({"name": name, "domain": domain, "method": method,
                        "frequent_rate_limit": frequent_rate_limit,
                        "rateLimit": True,
                        "exists": False,
                        "emailrecovery": None,
                        "phoneNumber": None,
                        "others": None})
            return
        out.append({"name": name, "domain": domain, "method": method,
                    "frequent_rate_limit": frequent_rate_limit,
                    "rateLimit": False,
                    "exists": exists,
                    "emailrecovery": None,
                    "phoneNumber": None,
                    "others": None})
    else:
        out.append({"name": name, "domain": domain, "method": method,
                    "frequent_rate_limit": frequent_rate_limit,
                    "rateLimit": True,
                    "exists": False,
                    "emailrecovery": None,
                    "phoneNumber": None,
                    "others": None})
