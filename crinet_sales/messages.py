from .config import SEGMENTS, load_company

def _seg(r):
    return SEGMENTS.get(r.get("segment") or "기타", SEGMENTS["기타"])

def email(r, c=None):
    c = c or load_company(); s = _seg(r)
    who = r.get("contact") or "담당자"
    subj = f"[{c['company']}] {r['name']} {r.get('segment','')} 현장 호흡보호구 공급 제안"
    body = f"""{r['name']} {who}님께,

{c['company']} {c['sender']}입니다.
{r.get('segment','귀사')} 작업 환경에서는 {s['hazard']}에 대한 호흡보호가 핵심입니다.
저희는 {s['pitch']} 중심으로 산업용마스크를 제안드리고 있습니다.

· 현장 유해요인에 맞는 제품 선정 상담(무료)
· 샘플 테스트 후 도입 여부 결정 가능
· 정기 납품·단가 협의

괜찮으시면 10분 통화 또는 샘플 발송 일정을 알려 주세요.
연락처: {c['phone']} / {c['email']}

{c['optout']}
"""
    return subj, body

def sms(r, c=None):
    c = c or load_company(); s = _seg(r)
    return f"(광고){c['company']} 산업용마스크 {s['hazard']} 대응 샘플/견적 안내 {c['phone']} 수신거부:{c['phone']}"[:90]

def call_script(r, c=None):
    c = c or load_company(); s = _seg(r)
    return [f"1) 인사: {c['company']} {c['sender']}, {r['name']} 안전·구매 담당자 연결 요청",
            f"2) 현황 질문: 현재 쓰시는 마스크 종류·월 사용량·구매처는?",
            f"3) 위험요인 확인: {s['hazard']} 노출 공정이 있는지",
            f"4) 제안: {s['pitch']}, 샘플 무상 테스트",
            "5) 클로징: 샘플 수령 주소·견적 담당자 이메일 확보, 다음 연락일 합의",
            "6) 거절 시: 구매 주기·타사 계약 만료 시점만 확인 후 종료"]

def followup(r, days, c=None):
    c = c or load_company()
    return f"{r['name']}님, {days}일 전 안내드린 산업용마스크 샘플 건 관련해 회신 부탁드립니다. {c['phone']}\n{c['optout']}"

def can_send_ad(r):
    """광고성 정보 전송은 사전 수신동의 필요(정보통신망법 제50조). 동의 없으면 발송 불가, 전화·방문만."""
    return str(r.get("consent")) in ("1", "True", "true")
