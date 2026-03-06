def _b(val):
    if val is None: return "N/A"
    try: return "${:,.1f}B".format(float(val)/1000000)
    except: return "N/A"
def _pct(val):
    if val is None: return "N/A"
    try: return "{:.2f}%".format(float(val))
    except: return "N/A"
def _dt(r):
    s=str(r); return "Q {}/{}/{}".format(s[4:6],s[6:8],s[:4]) if len(s)==8 else s
def build_text_chunks(bank_info, financials):
    C=[]
    C.append({"id":"overview","text":"JPMorgan Chase Bank NA FDIC Cert {}. Assets: {}.".format(bank_info.get("CERT","628"),_b(bank_info.get("ASSET")))})
    C.append({"id":"reg","text":"Well-capitalized: CET1>=6.5%, T1>=8.0%, Total>=10.0%. JPMorgan is a GSIB. NIM=net interest income/earning assets. ALLL=credit loss reserve."})
    for p in financials:
        dt=_dt(p.get("REPDTE")); r=str(p.get("REPDTE",""))
        try: nii=_b(float(p["INTINC"])-float(p["EINTEXP"]))
        except: nii="N/A"
        C.append({"id":"bs_"+r,"text":"Balance Sheet {}. Assets:{}. GrossLoans:{}. NetLoans:{}. ALLL:{}. Securities:{}. TotalDeposits:{}. DomesticDep:{}. ForeignDep:{}. Equity:{}.".format(dt,_b(p.get("ASSET")),_b(p.get("LNLSGR")),_b(p.get("LNLSNET")),_b(p.get("LNLSRES")),_b(p.get("SC")),_b(p.get("DEP")),_b(p.get("DEPDOM")),_b(p.get("DEPFOR")),_b(p.get("EQTOT")))})
        C.append({"id":"inc_"+r,"text":"Income {}. NetInc:{}. IntInc:{}. IntExp:{}. NII:{}. NonIntInc:{}. NonIntExp:{}. NIM:{}. ROA:{}. ROE:{}.".format(dt,_b(p.get("NETINC")),_b(p.get("INTINC")),_b(p.get("EINTEXP")),nii,_b(p.get("NONII")),_b(p.get("NONIX")),_pct(p.get("NIM")),_pct(p.get("ROA")),_pct(p.get("ROE")))})
        C.append({"id":"cap_"+r,"text":"Capital {}. CET1:{}. T1:{}. TotalRBC:{}.".format(dt,_pct(p.get("RBCT1EQ")),_pct(p.get("RBC1AAJ")),_pct(p.get("RBCRWAJ")))})
        C.append({"id":"loans_"+r,"text":"Loans {}. RE:{}. CI:{}. Consumer:{}. Gross:{}. Net:{}.".format(dt,_b(p.get("LNRE")),_b(p.get("LNCI")),_b(p.get("LNCON")),_b(p.get("LNLSGR")),_b(p.get("LNLSNET")))})
    return C
