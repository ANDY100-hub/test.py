"""회사·제품 정보. 실제 값은 data/company.json 으로 덮어쓰세요(저장소 커밋 금지 권장)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "pipeline.db"

DEFAULT_COMPANY = {
    "company": "크리넷",
    "sender": "영업담당 (이름 입력)",
    "phone": "000-0000-0000",
    "email": "sales@example.com",
    "address": "회사 주소 입력",
    # 수신거부 안내(광고성 정보 전송 시 법정 필수)
    "optout": "수신을 원하지 않으시면 회신 또는 아래 번호로 알려 주세요: 000-0000-0000",
    # 제품 라인: 실제 인증번호·등급은 반드시 사실대로 입력 (예: 안면부여과식 1급, KC·안전인증 번호)
    "products": [
        {"name": "산업용 방진마스크 (제품명 입력)", "spec": "등급·인증번호 입력", "fit": ["분진", "연마", "용접흄"]},
        {"name": "방독마스크 (제품명 입력)", "spec": "정화통 종류·인증번호 입력", "fit": ["유기용제", "도장"]},
    ],
}

def load_company():
    p = ROOT / "data" / "company.json"
    c = dict(DEFAULT_COMPANY)
    if p.exists():
        c.update(json.loads(p.read_text(encoding="utf-8")))
    return c

STAGES = ["발굴", "연락", "샘플/견적", "협상", "계약", "보류"]

# 업종별 유해요인·영업 포인트·기본 가중치 (실제 제안 시 현장 유해요인 확인 필수)
SEGMENTS = {
    "도장·도금": {"w": 30, "hazard": "유기용제·도료 미스트", "pitch": "방독마스크·정화통 교체주기 관리"},
    "용접·금속가공": {"w": 28, "hazard": "용접흄·연마분진", "pitch": "특급/1급 방진마스크, 착용감·호흡저항"},
    "조선·플랜트": {"w": 28, "hazard": "용접흄·도장·밀폐공간", "pitch": "대량 단가·정기납품·현장 보급"},
    "건설·해체": {"w": 24, "hazard": "석면·콘크리트 분진", "pitch": "현장 소모품 정기 공급"},
    "화학·제약": {"w": 26, "hazard": "화학물질·분말", "pitch": "물질별 정화통·방독 적합성 상담"},
    "시멘트·광업·석재": {"w": 24, "hazard": "광물성 분진(규산)", "pitch": "특급 방진·작업환경측정 연계"},
    "목재·가구": {"w": 18, "hazard": "목분진", "pitch": "경제형 방진마스크 대량 공급"},
    "폐기물·재활용": {"w": 18, "hazard": "분진·유해가스·냄새", "pitch": "복합형 마스크"},
    "공공기관·입찰": {"w": 20, "hazard": "분진·유해물질", "pitch": "조달 등록·입찰 참가"},
    "기타": {"w": 8, "hazard": "미확인", "pitch": "현장 유해요인 확인 후 제안"},
}
