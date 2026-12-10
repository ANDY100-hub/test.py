"""산업단지 입주기업 CSV(공공데이터포털 등) → 리드 CSV 변환. 업종·생산품 키워드로 세그먼트 자동 분류."""
import csv

ALIASES = {
    "name": ("기업명", "회사명", "업체명", "상호", "입주기업명"),
    "addr": ("주소", "기업소재지", "소재지", "공장주소"),
    "industry": ("업종명", "주요업종", "업종", "주업종"),
    "product": ("생산품", "주요생산품", "사업개요", "주생산품"),
    "phone": ("전화번호", "대표전화", "전화"),
    "employees": ("종업원수", "종사자수", "고용인원"),
}
RULES = [  # (세그먼트, 키워드) 앞에서부터 우선
    ("도장·도금", ("도금", "도장", "표면처리", "도료", "페인트", "코팅", "아노다이징")),
    ("조선·플랜트", ("선박", "조선", "플랜트", "해양", "선체")),
    ("용접·금속가공", ("용접", "금속", "주조", "단조", "절삭", "프레스", "판금", "기계", "열처리", "연마")),
    ("화학·제약", ("화학", "의약", "제약", "고무", "플라스틱", "수지")),
    ("목재·가구", ("목재", "가구")),
    ("시멘트·광업·석재", ("시멘트", "석재", "광물", "레미콘")),
    ("폐기물·재활용", ("폐기물", "재활용", "재생")),
]

def pick(row, key):
    for a in ALIASES[key]:
        if row.get(a):
            return row[a].strip()
    return ""

def classify(text):
    for seg, kws in RULES:
        if any(k in text for k in kws):
            return seg
    return "기타"

def convert(src, dst, source_label="산업단지 입주기업", only=None):
    """only: 지정 시 해당 세그먼트만 남김(예: {'도장·도금','용접·금속가공'}). 반환: 기록 건수."""
    n = 0
    with open(src, encoding="utf-8-sig", newline="") as f, open(dst, "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["name", "segment", "region", "contact", "email", "phone", "source", "note", "employees", "consent"])
        for row in csv.DictReader(f):
            name = pick(row, "name")
            if not name:
                continue
            ind, prod = pick(row, "industry"), pick(row, "product")
            seg = classify(f"{name} {ind} {prod}")
            if only and seg not in only:
                continue
            emp = "".join(ch for ch in pick(row, "employees") if ch.isdigit())
            w.writerow([name, seg, pick(row, "addr"), "", "", pick(row, "phone"), source_label,
                        f"업종:{ind} 생산품:{prod}".replace(",", " ")[:120], emp or 0, 0])
            n += 1
    return n
