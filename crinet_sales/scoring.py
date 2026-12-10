from .config import SEGMENTS

def score_lead(r):
    """0~100. 업종 위험도 + 규모 + 연락 가능성 + 출처 가중. 근거는 explain()."""
    return min(100, sum(v for _, v in explain(r)))

def explain(r):
    seg = SEGMENTS.get(r.get("segment") or "기타", SEGMENTS["기타"])
    out = [("업종(" + (r.get("segment") or "기타") + ")", seg["w"])]
    emp = int(r.get("employees") or 0)
    out.append(("규모", 25 if emp >= 200 else 18 if emp >= 50 else 10 if emp >= 10 else 0))
    out.append(("연락처", (10 if r.get("email") else 0) + (5 if r.get("phone") else 0)))
    out.append(("수신동의", 15 if str(r.get("consent")) in ("1", "True", "true") else 0))
    out.append(("입찰/조달 근거", 15 if "입찰" in (r.get("source") or "") or "조달" in (r.get("source") or "") else 0))
    return out
