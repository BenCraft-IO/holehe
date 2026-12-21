from holehe.core import *
from holehe.localuseragent import *


async def sindabad(email, client, out):
    name = "sindabad"
    domain = "sindabad.com"
    method = "register"
    frequent_rate_limit = False

    headers = {
        'User-Agent': random.choice(ua["browsers"]["chrome"]),
        'Accept': 'application/json',
        'Accept-Language': 'en-US;q=0.5,en;q=0.3',
        'Content-Type': 'application/json',
        'Origin': 'https://sindabad.com',
        'Referer': 'https://sindabad.com/',
        'Connection': 'keep-alive',
    }

    # Silent availability check used by the site's own sign-up form before
    # the email-OTP step, which this module never calls. Magento semantics:
    # true = email available (not registered), false = already registered.
    async def is_available(address):
        req = await client.post(
            'https://m2ce.sindabad.com/rest/V1/customers/isEmailAvailable',
            headers=headers,
            json={"customer_email": address, "website_id": 1},
            timeout=60,
        )
        if req.status_code != 200:
            return None
        try:
            result = json.loads(req.text)
        except Exception:
            return None
        if isinstance(result, bool):
            return result
        return None

    available = await is_available(email)
    if available is None:
        out.append({"name": name, "domain": domain, "method": method,
                    "frequent_rate_limit": frequent_rate_limit,
                    "rateLimit": True,
                    "exists": False,
                    "emailrecovery": None,
                    "phoneNumber": None,
                    "others": None})
        return

    exists = not available

    # The site's frontend re-checks the dot-stripped local part for Gmail
    # addresses, since Gmail ignores dots; mirror that so a registration
    # under a dotted variant is not missed.
    if not exists and email.lower().endswith("@gmail.com"):
        local = email.split("@")[0]
        dotless = local.replace(".", "") + "@gmail.com"
        if dotless.lower() != email.lower():
            available_dotless = await is_available(dotless)
            if available_dotless is False:
                exists = True

    out.append({"name": name, "domain": domain, "method": method,
                "frequent_rate_limit": frequent_rate_limit,
                "rateLimit": False,
                "exists": exists,
                "emailrecovery": None,
                "phoneNumber": None,
                "others": None})
