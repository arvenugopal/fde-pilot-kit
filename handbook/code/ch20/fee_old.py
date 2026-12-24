# [region old]
def fee(o, c):
    r = 0
    if o["country"] == "DE" or o["country"] == "AT":
        if o["kg"] > 0:
            if o["kg"] <= 30:
                if o["kg"] <= 5:
                    r = 490
                else:
                    r = 990
                if o["country"] == "AT":
                    r = r + 500
                if o["express"]:
                    if o["country"] == "DE":
                        r = r * 2
                    else:
                        return -1
                if c["tier"] == "gold":
                    if o["total"] >= 5000:
                        if not o["express"]:
                            r = 0
                    else:
                        r = r - 100
                else:
                    if o["total"] >= 10000:
                        if not o["express"]:
                            r = 0
            else:
                r = 4900
                if o["country"] == "AT":
                    r = r + 2000
        else:
            return -1
    else:
        return -1
    return r
# [end old]
