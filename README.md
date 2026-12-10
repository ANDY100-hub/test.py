# 크리넷 산업용마스크 마케팅·영업 자동화

| 구성 | 위치 | 역할 |
|---|---|---|
| CLI (Python 표준 라이브러리) | `crinet_sales/` | 리드 CSV 가져오기, 점수화, 이메일/문자/전화 문안 생성, 단계 관리, 입찰 목록 |
| 웹 대시보드 | `webapp/index.html` | 브라우저에서 파이프라인·리드·문안 생성 (localStorage, 외부 전송 없음) |
| 시드 데이터 | `data/` | BOIM(보임) 조회 결과 기반 초기 리드·입찰 1건 |

## 사용
```
python -m crinet_sales import data/seed_leads.csv
python -m crinet_sales list
python -m crinet_sales draft 1 --channel email|sms|call
python -m crinet_sales stage 1 연락
python -m crinet_sales report
python -m unittest discover -s tests
```
회사 정보(담당자·연락처·제품 인증번호)는 `data/company.json`으로 덮어씁니다(`config.DEFAULT_COMPANY` 키 참조, git 제외).

## 원칙
- 자동 **발송은 하지 않고** 문안만 생성합니다. 수신동의 없는 이메일·문자 광고는 막습니다(정보통신망법 제50조 취지).
- BOIM 데이터는 상호·업종·지역 위주이며 연락처가 거의 없습니다. 연락처는 직접 확보해 입력하세요.
- 제품 등급·인증번호는 사실대로만 입력하세요(허위·과장 표시 금지).
