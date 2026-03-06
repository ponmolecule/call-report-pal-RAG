import requests

FDIC_API  = "https://banks.data.fdic.gov/api"
JPMC_CERT = "628"

FINANCIAL_FIELDS = [
    "REPDTE","CERT","ASSET","LNLSGR","LNLSNET","LNLSRES","SC",
    "DEP","DEPDOM","DEPFOR","EQTOT","INTANG",
    "NETINC","INTINC","EINTEXP","NONII","NONIX",
    "NIM","ROA","ROE","RBCRWAJ","RBC1AAJ","RBCT1EQ",
    "LNRE","LNCI","LNCON","LNAG",
]

def get_bank_info():
    r = requests.get(f"{FDIC_API}/institutions",
        params={"filters":f"CERT:{JPMC_CERT}","fields":"CERT,NAME,CITY,STALP,ASSET","limit":1},
        timeout=10)
    r.raise_for_status()
    d = r.json()
    return d["data"][0]["data"] if d.get("data") else {}

def get_financials(n_periods=8):
    r = requests.get(f"{FDIC_API}/financials",
        params={"filters":f"CERT:{JPMC_CERT}","fields":",".join(FINANCIAL_FIELDS),
                "limit":n_periods,"sort_by":"REPDTE","sort_order":"DESC","offset":0},
        timeout=15)
    r.raise_for_status()
    return [d["data"] for d in r.json().get("data",[])]
