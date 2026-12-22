# -*- coding: utf-8 -*-
"""AIMarker(aimarker.kr) 정적 사이트 만들기.
_src/pages/*.html 의 본문에 공통 머리 · 머리글 · 바닥글을 씌워 저장소 루트에 페이지를 씁니다.

    python3 _src/build.py

페이지 파일 첫머리 주석에 정보를 적습니다.
<!--
path: site/            (저장소 안 위치, 루트는 빈 값)
key: site              (메뉴 강조)
title: 페이지 제목
desc: 설명(검색 · 공유용)
scripts: assets/site.js (쉼표로 여러 개, 루트 기준)
-->
본문에서 {{root}} 는 루트까지의 상대 경로, {{ico:이름}} 은 아이콘, {{logo}} 는 로고로 바뀝니다.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VER = "20261222a"
TODAY = "2026-11-26"

# 13.10 CSS 묶음(속도): 페이지마다 따로 읽던 CSS(최대 10개)를 두 파일로 합치고 줄임(rcssmin 이 있으면, 없으면 그대로 이어 붙임).
#   세 묶음(순서 그대로): assets/b-base.css = 글꼴 + am.css(모든 페이지 같음) → assets/b-<8자리>.css = (site4 · v8) + 페이지 styles(없으면 생략)
#   → assets/b-core.css = v9 · v10 · v11 · v13(모든 페이지 같음). 같은 두 묶음은 한 번 받으면 다른 페이지에서 다시 받지 않음.
#   CSS 를 고칠 때는 지금처럼 assets/*.css 원본을 고치고 빌드하면 묶음이 다시 만들어짐(묶음 파일은 직접 고치지 않음).
#   글꼴 Pretendard 는 13.10 부터 우리 주소(assets/fonts/pretendard/, SIL OFL 1.1)에서 읽음(외부 CDN 연결 없음).
CSS_BASE = ["assets/fonts/pretendard.css", "assets/am.css"]
CSS_CORE = ["assets/v9.css", "assets/v10.css", "assets/v11.css", "assets/v13.css"]
_BUNDLES = {}


def css_min(src):
    try:
        import rcssmin
        return rcssmin.cssmin(src, keep_bang_comments=True)
    except Exception:
        return src


def css_bundle(files, name=None):
    """루트 기준 CSS 목록 → assets/b-<이름>.css(한 번만 만듦). 묶음은 assets/ 에 있어 원본의 url(…) 이 그대로 맞음"""
    key = tuple(files)
    if key in _BUNDLES:
        return _BUNDLES[key]
    rel = "assets/b-%s.css" % (name or hashlib.md5("|".join(files).encode()).hexdigest()[:8])
    parts = []
    for f in files:
        src = open(os.path.join(ROOT, f), encoding="utf-8").read()
        if f.startswith("assets/fonts/"):
            src = src.replace("url(pretendard/", "url(fonts/pretendard/")
        parts.append(css_min(src).strip())
    out = "/* AIMarker CSS 묶음(빌드가 만듦, 원본: %s) */\n" % ", ".join(f.replace("assets/", "") for f in files) + "\n".join(parts) + "\n"
    fp = os.path.join(ROOT, rel)
    if not os.path.exists(fp) or open(fp, encoding="utf-8").read() != out:
        with open(fp, "w", encoding="utf-8") as fh:
            fh.write(out)
    _BUNDLES[key] = rel
    return rel
# 운영사 정보(skkc.co.kr 바닥글과 같게, 비어 있는 칸은 표시하지 않음)
BIZ = {"name": "성균관컨설팅", "ceo": "이채연", "no": "272-32-01885", "addr": "연구실 경기도 수원시 장안구 서부로 2066 성균관대학교 브릿지팩토리", "mail": "contact@skkc.co.kr", "tel": "", "ecom": "제2026-경기송탄-0622"}
SITE = "https://aimarker.kr/"
# 13.20 브랜드 이름 변형: 띄어 쓴 'ai marker' · '에이아이마커' · 'AI 마커' 로 찾아도 이 사이트가 나오게(검색 엔진 · AI 검색이 같은 이름으로 알아보도록)
#   BRAND_ALT = 회사(Organization) 별칭, SITE_ALT = 사이트(WebSite) 별칭(구글 사이트 이름은 name 'AIMarker' 를 먼저 쓰고 별칭은 순서대로 참고). 제목 · 설명 · 바닥글 · 로고 대체 글은 'AIMarker(AI Marker · 에이아이마커)'
BRAND_ALT = ["AI Marker", "에이아이마커", "AI마커", "AI 마커", "에이아이 마커"]
SITE_ALT = ["AI Marker", "에이아이마커", "AI마커"]
# 13.9 IndexNow(네이버 · 빙에 새 주소를 바로 알림) 키. 저장소 맨 위 <키>.txt 로 빌드가 만듦. 바꾸면 그 파일도 바뀜
INDEXNOW_KEY = "1de864c48f9e9af51b7ddbb0cf4b9cfc"
# 13.11 플레이 스토어 앱(TWA, PWABuilder 로 만든 kr.aimarker.app). 빌드가 /.well-known/assetlinks.json 을 만듦.
#   지문은 PWABuilder 가 만든 업로드 키(signing.keystore). 플레이 콘솔에 올린 뒤 '앱 무결성 > 앱 서명 키'의 SHA-256 지문을 아래 목록에 더해야 스토어에서 받은 앱이 주소창 없이 열림.
ANDROID_APP = {"package": "kr.aimarker.app", "sha256": [
    "24:FA:A6:79:48:4C:20:E8:17:1A:1F:39:09:2D:93:A4:E3:A7:05:47:7A:56:7C:C0:1E:60:DF:F4:06:22:00:39",   # 업로드 키(PWABuilder, 10.27)
]}

# ---------- 10.0 상품 · 요금(한 곳에서 관리: 요금 칸 {{tiers:키}} · 결제 시트 assets/products.js) ----------
# 결제는 공식 결제처 성균관컨설팅(skkc.co.kr) 쇼핑몰. 상품을 등록하면 SHOP_IDX 에 상품 번호를 적으세요.
# 13.11c 비어 있는 상품(기업 GEO 세팅 · 월 관리 · AI 서비스 마킹 · 옵션 · 묶음)은 원 가격 대신 토큰으로: 결제 시트가 기업 토큰 충전(credit-b10 · b30 · b100 = 아임웹 38~40)과 받은 토큰 코드로 주문을 엶(order.js tokFirst).
SHOP_URL = "https://skkc.co.kr/shop_view?idx=%s&kaiec_buy=1"
SHOP_IDX = {
    # 13.7(10.26) AI 마킹 4개 등록(설치 포함 · 1개월 · 12개월 선결제, 자동 재결제 없음). 정기구독(자동 결제) 승인 뒤 월 상품을 바꿈
    "label-standard-m": "41", "label-standard-y": "42", "label-business-m": "43", "label-business-y": "44",
    # 13.11d(10.27) 기업 GEO 세팅 3 · 월 관리 2 를 아임웹 디지털 상품으로(브랜드 · AI 마킹과 같은 바로 결제, 사이트 표시는 토큰). 부가세 포함 판매가
    "geo-lite": "84", "geo-standard": "85", "geo-pro": "86", "geocare-care-m": "87", "geocare-grow-m": "88",
    "service-starter-m": "", "bundle-trust": "",
    # 12.1 토큰(개인은 AI 휴머나이징 충전 창, 기업 credit-* 는 결제 시트). 비어 있으면 결제 안내 메일로. kaiec_buy=1 이면 바로 결제 페이지로 열림
    # 13.17(10.31) 개인 토큰 새 요금(대표): 라이트 lt · 플러스 pl · 프로 pr(BEST 추천) · 맥스 mx(최고 혜택) = 아임웹 96 · 97 · 98 · 99(결제하면 서버가 바로 코드 메일).
    # 예전 t10 · t40 · t80(89~91)과 34~37 은 이 사이트에서 팔지 않음(예전 링크로 산 주문도 코드는 그대로 나감). 기업 38~40 은 그대로
    "lt": "96", "pl": "97", "pr": "98", "mx": "99", "credit-b10": "38", "credit-b30": "39", "credit-b100": "40",
    # 13.9(10.27) 기업 AI 검색 등록(자영업자 GEO 세팅) 2개. skkc.co.kr 디지털 상품 81(108,900원) · 82(319,000원), 부가세 포함 금액
    "local-basic": "81", "local-year": "82",
}
CATALOG = {
    "label": {"name": "AI 마킹", "vat": "부가세 별도", "tiers": [
        {"id": "label-free", "name": "무료", "who": "개인 · 1인 사이트", "price": "무료", "note": "사이트 1개까지", "per": "", "cta": "무료로 시작", "href": "site/",
         "feat": ["코드 한 줄로 사이트 속 AI 이미지 · 영상 · 글에 AI 마크 자동 부착", "AI 마크와 근거 창, AI 마킹 안내 창", "점검 모드: 무엇을 왜 표시했는지 한눈에", "검색 · AI가 읽는 표시(구조화 데이터) 자동", "파일 AI 마킹과 서명 마크(웹 도구) 무료"]},
        {"id": "label-standard", "name": "스탠다드", "who": "1인 사업자 · 소상공인", "price": "9,900원", "per": "월", "m": 9900, "y": 99000,
         "feat": ["무료의 모든 기능", "설치는 저희가 합니다(원격, 사이트 1개)", "AIMarker 등록 사이트: 확인 페이지에 회사와 담당자 표시", "안내 창에 문의처와 등록 확인 링크", "매달 AI 마킹 현황 메일 리포트", "서명 마크에 회사 이름과 등록 사이트 표시"]},
        {"id": "label-business", "name": "비즈니스", "who": "소규모 · 중견 기업", "price": "49,000원", "per": "월", "m": 49000, "y": 490000, "best": "추천",
         "feat": ["스탠다드의 모든 기능, 사이트 3개", "설치와 위치 규칙 설정은 저희가(상세페이지 · 배너 · 블로그)", "표시 누락 점검 매주, 새 AI 콘텐츠 알림", "AI 활용 고지문과 사내 AI 마킹 가이드", "API로 서명 마크 대량 발급, 감사 기록과 분기 보고서", "API 키(하루 1만 회), 담당자 온라인 교육 1회"]},
        {"id": "label-enterprise", "name": "엔터프라이즈", "who": "대기업 · 공공기관 · 학교", "price": "견적", "note": "월 3,000토큰부터", "per": "", "cta": "견적 받기", "href": "contact/?plan=label-enterprise&type=enterprise",
         "feat": ["사이트 · 건수 제한 없음", "우리 브랜드로 표시(화이트 라벨)", "전용 규칙과 내부 시스템 연동(API · MCP · 대량 처리)", "보안 검토, 계약서 · 세금계산서, 서비스 수준 협약", "표시 정책 수립과 임직원 교육"]},
    ]},
    "service": {"name": "AI 서비스 마킹", "vat": "부가세 별도", "tiers": [
        {"id": "service-starter", "name": "스타터", "who": "생성형 AI 서비스를 막 시작한 곳", "price": "99,000원", "per": "월", "m": 99000,
         "feat": ["결과물마다 서명된 AIMarker 마크(월 1만 건)", "파일 속 출처 기록(IPTC · XMP)과 보이는 AI 마크", "이용자 사전 고지 문구와 약관 문안", "다운로드할 때 한 번 안내하는 창", "이메일 지원"]},
        {"id": "service-growth", "name": "그로스", "who": "이용자가 빠르게 느는 서비스", "price": "490,000원", "per": "월", "m": 490000, "best": "추천",
         "feat": ["서명된 마크 월 10만 건", "AI기본법 제31조 표시 정책 문서", "실제와 헷갈리는 결과물(딥페이크) 보이는 표시 규칙", "감사 기록과 분기 보고서", "기술 지원(영업일 당일 답변)"]},
        {"id": "service-enterprise", "name": "엔터프라이즈", "who": "대형 플랫폼 · 기관", "price": "견적", "note": "처리 건수와 설치 방식에 맞춰", "per": "", "cta": "견적 받기", "href": "contact/?plan=service-enterprise&type=ai",
         "feat": ["대량 처리와 전용 한도", "사내 설치형 판정 엔진 라이선스", "보안 검토와 서비스 수준 협약", "넘는 건수는 1,000건 단위로 정산"]},
    ]},
    "geo": {"name": "AI 검색 노출 최적화", "vat": "부가세 별도, 1회", "tiers": [
        {"id": "geo-lite", "name": "라이트", "who": "1인 · 소상공인, 페이지 10개까지", "price": "199,000원", "per": "1회", "m": 199000,
         "feat": ["AI 검색 노출 진단 리포트(100점, 7영역)", "AI 크롤러 출입 설정(ChatGPT · Claude · Perplexity · 구글 · 네이버 등 17종)", "구조화 데이터(회사 · 상품 기본) 설치", "llms.txt 작성과 등록", "네이버 서치어드바이저 · 구글 서치 콘솔 등록, 사이트맵 제출", "설치 뒤 다시 진단, 전후 비교"]},
        {"id": "geo-standard", "name": "스탠다드", "who": "소규모 기업, 페이지 30개까지", "price": "490,000원", "per": "1회", "m": 490000, "best": "추천",
         "feat": ["라이트의 모든 것", "AI가 인용하는 자주 묻는 질문 20개 작성 · 설치", "페이지별 제목 · 설명 · 요약 문장 다듬기", "경쟁사 1곳과 나란히 비교", "빙 웹마스터 등록, 브랜드 정보 한 줄로 맞추기", "첫 달 AI 답변 언급 리포트"]},
        {"id": "geo-pro", "name": "프로", "who": "쇼핑몰 · 중견 기업, 페이지 100개 · 상품 500개", "price": "1,490,000원", "per": "1회", "m": 1490000,
         "feat": ["스탠다드의 모든 것", "상품 구조화 데이터와 AI 쇼핑 상품 피드", "가격 · 재고 · 리뷰 정보 구조화", "경쟁사 3곳 비교 리포트", "상품 이미지 AI 마킹 2,000건", "원격 설치까지"]},
        {"id": "geo-enterprise", "name": "엔터프라이즈", "who": "대기업 · 공공기관 · 학교, 여러 사이트", "price": "견적", "note": "39,000토큰부터", "per": "", "cta": "견적 받기", "href": "contact/?plan=geo-enterprise&type=enterprise",
         "feat": ["여러 사이트와 영문 페이지", "맞춤 콘텐츠 전략과 분기 리포트", "담당자 교육과 내부 가이드", "계약서 · 세금계산서"]},
    ]},
    "geocare": {"name": "AI 검색 관리(월)", "vat": "부가세 별도", "tiers": [
        {"id": "geocare-care", "name": "AI 검색 관리", "full": "AI 검색 관리(월 관리)", "who": "세팅을 마치고 꾸준히 관리할 회사", "price": "99,000원", "per": "월", "m": 99000,
         "feat": ["매달 다시 진단과 크롤러 변화 알림", "AI 답변 언급 모니터링: 질문 20개를 ChatGPT · 제미나이 · 퍼플렉시티 · 네이버에 물어 기록", "월간 리포트와 다음 달 할 일"]},
        {"id": "geocare-grow", "name": "AI 검색 성장", "full": "AI 검색 성장(월 관리)", "who": "경쟁이 센 업종", "price": "290,000원", "per": "월", "m": 290000, "best": "추천",
         "feat": ["관리의 모든 것", "AI가 인용하기 좋은 글 매달 2편", "자주 묻는 질문 · 상품 피드 갱신", "경쟁사 추적과 분기 전략 회의"]},
    ]},
}
# 13.9(10.27) 기업 AI 검색 등록(자영업자 GEO 세팅): 병원 · 네일샵 · 카페 · 학원 · 부동산 등 모든 로컬 브랜드. 세 가지로만(복잡하지 않게)
CATALOG["local"] = {"name": "기업 AI 검색 등록", "vat": "부가세 별도", "tiers": [
    {"id": "local-basic", "name": "등록", "full": "기업 AI 검색 등록", "who": "브랜드 · 병원 · 매장 1곳, 홈페이지 없어도", "price": "99,000원", "per": "1회", "m": 99000, "note": "등록 뒤 한 달 수정 2번",
     "feat": ["AI가 읽는 브랜드 페이지 1개(aimarker.kr/p/브랜드 이름/), 업종별 구조화 데이터", "손님이 AI에게 묻는 질문 15개와 답", "구글 · 네이버 · 빙 검색 등록, 새 페이지는 네이버 · 빙에 바로 알림",
              "네이버 플레이스 · 카카오맵 · 구글 지도 정보 맞춤 목록", "업종 광고 표현 점검(의료 · 뷰티 · 식품 · 일반 규칙)", "등록 뒤 다시 진단해 전후 비교"]},
    {"id": "local-year", "name": "등록 + 1년 관리", "full": "기업 AI 검색 등록 + 1년 관리", "who": "꾸준히 손님을 늘리고 싶은 브랜드", "price": "290,000원", "per": "1회", "m": 290000, "note": "1년 관리 포함", "best": "추천",
     "feat": ["등록의 모든 것", "홈페이지가 있으면 구조화 데이터 · 자주 묻는 질문 · llms.txt 설치까지", "네이버 플레이스 · 카카오맵 · 구글 비즈니스 프로필 정보 정리(대표님 계정에서 함께)",
              "1년 동안 바뀌는 정보 반영(영업시간 · 메뉴 · 가격, 월 4번까지)", "매달 AI 답변 확인 리포트: 질문 10개를 ChatGPT · 제미나이 · 네이버 · 구글에", "리뷰 답글 문구 매달 5개, 같은 상권 매장 3곳과 분기 비교"]},
    {"id": "local-multi", "name": "여러 지점", "who": "프랜차이즈 · 병원 그룹, 지점 3곳부터", "price": "견적", "note": "지점마다 AI 브랜드 페이지와 정보 맞춤", "per": "", "cta": "견적 받기", "href": "contact/?plan=local-multi&type=local",
     "feat": ["지점마다 AI 브랜드 페이지와 구조화 데이터", "본사 홈페이지의 지점 찾기 페이지 구조화", "지점 정보 한 번에 바꾸기(영업시간 · 휴무 · 가격)", "지점별 AI 답변 확인 리포트", "계약서 · 세금계산서"]},
]}
# 13.5 기업 토큰은 'GEO 스타터 · 비즈니스 · 맥스'(AI 검색 노출 최적화 중심, 모든 기업 기능에 같은 토큰). 부가세 별도, 결제는 부가세 포함 금액
CATALOG["credit"] = {"name": "기업 토큰", "vat": "부가세 별도, 세금계산서", "tiers": [
    {"id": "credit-b10", "name": "GEO 스타터", "full": "GEO 스타터(기업 토큰 4,500)", "who": "1인 기업 · 소상공인, 사이트 하나부터", "price": "200,000원", "per": "충전", "m": 200000, "cr": 4500, "base": 2000, "note": "2,000토큰 + 2,500토큰 더", "cta": "충전하기",
     "use": "AI 검색 노출 최적화 라이트 세팅(1,990토큰) + AI 마킹 스탠다드 12개월(990토큰) + 광고 문구 검수 1개월(990토큰)을 하고도 <b>530토큰</b>이 남습니다",
     "feat": ["AI 검색 노출 최적화 세팅과 월 관리, AI 마킹 요금제, 추가 옵션을 같은 토큰으로", "AI 작성률 검사 · 휴머나이징 · API 요청에도 한 코드로", "세금계산서", "모자라면 같은 코드에 충전, 남은 토큰은 사라지지 않음"]},
    {"id": "credit-b30", "name": "GEO 비즈니스", "full": "GEO 비즈니스(기업 토큰 12,500)", "who": "소규모 · 중견 기업, 쇼핑몰과 브랜드", "price": "500,000원", "per": "충전", "m": 500000, "cr": 12500, "base": 5000, "best": "추천", "note": "5,000토큰 + 7,500토큰 더", "cta": "충전하기",
     "use": "AI 검색 노출 최적화 스탠다드 세팅(4,900토큰) + AI 마킹 비즈니스 12개월(4,900토큰) + 경쟁사 비교 리포트(1,900토큰)를 하고도 <b>800토큰</b>이 남습니다",
     "feat": ["GEO 스타터의 모든 것", "쓴 내역 정리와 부서별 코드 나누기(요청 시)", "세금계산서", "모자라면 같은 코드에 충전, 남은 토큰은 사라지지 않음"]},
    {"id": "credit-b100", "name": "GEO 맥스", "full": "GEO 맥스(기업 토큰 30,000)", "who": "쇼핑몰 · 중견 기업, 여러 팀이 함께 쓰는 기관", "price": "1,000,000원", "per": "충전", "m": 1000000, "cr": 30000, "base": 10000, "note": "10,000토큰 + 20,000토큰 더", "cta": "충전하기",
     "use": "AI 검색 노출 최적화 프로 세팅(14,900토큰) + AI 검색 성장 월 관리 5개월(14,500토큰)을 하고도 <b>600토큰</b>이 남습니다",
     "feat": ["GEO 비즈니스의 모든 것", "담당자 안내와 사용 가이드", "기관 계약서", "세금계산서, 남은 토큰은 사라지지 않음"]},
    {"id": "credit-ent", "name": "맞춤", "who": "더 많이 · 정기 충전", "price": "견적", "note": "기관 계약 · 연간 충전", "per": "", "cta": "견적 받기", "href": "contact/?plan=credit-ent&type=enterprise",
     "feat": ["필요한 만큼 맞춰 충전", "정기 충전 · 연간 계약", "전용 API 한도", "계약서 · 세금계산서"]},
]}
# 13.0 추가 옵션도 결제 시트에서 바로 주문(카드 · 토큰 · 계좌이체). 요금 칸으로는 쓰지 않음
CATALOG["addon"] = {"name": "추가 옵션", "vat": "부가세 별도", "tiers": [
    {"id": "addon-install", "name": "설치 대행", "full": "AI 마킹 설치 대행", "who": "코드 넣기가 어려운 사이트", "price": "99,000원", "per": "1회", "m": 99000,
     "feat": ["우리 사이트에 코드 한 줄을 대신 넣기(원격, 사이트 1개)", "위치 규칙 정하기", "점검 모드로 확인까지"]},
    {"id": "addon-compare", "name": "경쟁사 비교 리포트", "full": "AI 검색 경쟁사 비교 리포트", "who": "AI 검색 경쟁이 센 업종", "price": "190,000원", "per": "1회", "m": 190000,
     "feat": ["경쟁사 3곳까지 AI 검색 준비 점수", "영역별 차이와 따라잡을 순서", "한 권의 리포트로"]},
    {"id": "addon-check", "name": "광고 문구 검수", "full": "광고 문구 검수(월 50건)", "who": "상세페이지 · 배너 · SNS 문구를 자주 내는 곳", "price": "99,000원", "per": "월", "m": 99000,
     "feat": ["월 50건의 위험 후보와 근거, 바꿀 말", "광고주 승인 링크", "법률 자문은 아닙니다"]},
    {"id": "addon-guide", "name": "사내 AI 마킹 가이드", "full": "사내 AI 마킹 가이드", "who": "표시 기준을 정해야 하는 회사 · 기관", "price": "900,000원", "per": "1회", "m": 900000,
     "feat": ["표시 문구, 위치, 검토 절차", "한국AI윤리위원회 표시 기준 바탕", "우리 회사 기준 문서"]},
    {"id": "addon-edu", "name": "AI 마킹 실무 교육", "full": "AI 마킹 실무 교육(2시간)", "who": "담당자 교육이 필요한 곳", "price": "500,000원", "per": "1회", "m": 500000,
     "feat": ["담당자 대상 2시간(온라인 또는 방문)", "AI기본법과 플랫폼 규칙", "우리 회사 사례로"]},
]}
BUNDLES = [{"id": "bundle-trust", "name": "AI 신뢰 올인원", "who": "소규모 · 중견 기업", "was": "980,000원", "price": "790,000원", "m": 790000,
            "feat": ["AI 검색 노출 최적화 스탠다드(1회)", "AI 마킹 비즈니스 12개월", "AI 활용 고지문 · 사내 AI 마킹 가이드"]}]


def tiers_html(key, root, pick=None):
    """요금 칸(11.0): 이름 · 대상 → 값 → 보조 줄(12개월, 보통 얼마부터) → 버튼 → 포함 기능.
    값과 버튼이 칸마다 같은 높이에 오도록 모든 칸이 같은 다섯 줄 구조. 주 버튼(파랑)는 '추천' 칸 하나만.
    pick: 그 페이지가 권하는 칸 id 끝(예: {{tiers:geo:pro}} 이면 geo-pro 를 '추천'으로, 다른 칸의 추천은 뺌)."""
    c = CATALOG[key]
    out = []
    need_link = False
    for t0 in c["tiers"]:
        t = dict(t0)
        if pick:
            if t["id"] == "%s-%s" % (key, pick):
                t["best"] = t0.get("best") or "추천"
            else:
                t.pop("best", None)
        feats = "".join('<li>%s<span>%s</span></li>' % (ico("check"), f) for f in t["feat"])
        # 13.7 값(원)은 적지 않고 토큰만(1토큰 100원은 칸 아래 한 줄에). 결제 금액은 결제 시트에서
        per = ""
        if t.get("m") and key != "credit":
            big = '%s%s토큰' % ("월 " if t.get("per") == "월" else "", format(t["m"] // TOKEN_WON, ","))
            if t.get("y"):
                sub = '12개월 %s토큰(10개월 값, 2개월 값 절약)' % format(t["y"] // TOKEN_WON, ",")   # 13.8c 정기구독 대신 12개월 선결제를 권함
            elif t.get("per") == "1회":
                sub = '1회 · ' + t["note"] if t.get("note") else '1회'
            else:
                sub = t.get("note", "")
        else:
            big = t["price"]
            per = ('<span>/ %s</span>' % t["per"]) if t.get("per") else ""
            sub = t.get("note", "")
        sub = '<p class="yr">%s</p>' % (sub or '<span aria-hidden="true">&nbsp;</span>')
        best = (' <em class="k-best">%s</em>' % t["best"]) if t.get("best") else ""
        kind = "k-btn-p" if t.get("best") else "k-btn-l"
        if t.get("href"):
            btn = '<a class="k-btn %s" href="%s%s">%s</a>' % (kind, root, t["href"], t.get("cta", "자세히"))
        else:
            has_idx = any(SHOP_IDX.get(t["id"] + sfx) for sfx in ("", "-m", "-y"))   # 13.10 결제 페이지(아임웹 상품)가 있으면 '결제하기', 없으면 '주문하기'
            need_link = need_link or not has_idx
            btn = '<button class="k-btn %s" type="button" data-buy="%s"%s>%s</button>' % (kind, t["id"], ' data-per="y"' if t.get("y") else '', t.get("cta", "결제하기" if has_idx else "주문하기"))   # 13.8c 12개월이 있는 상품은 시트가 12개월로 열림
        out.append('<div class="k-plan%s" id="%s"><div class="hd"><h3>%s%s</h3><p class="who">%s</p></div><p class="pr"><b>%s</b>%s</p>%s%s<ul>%s</ul></div>'
                   % (" best" if t.get("best") else "", t["id"], t["name"], best, t["who"], big, per, sub, btn, feats))
    n = len(c["tiers"])
    cls = " c4" if n == 4 else (" c2" if n == 2 else "")
    if need_link:   # 13.11c 결제 페이지(아임웹 상품)가 없는 상품은 원 가격 · 결제 링크 대신 기업 토큰으로
        return ('<div class="k-plans ds-plans%s">%s</div><p class="k-small k-vat">1토큰은 100원이고 부가세 별도입니다. 이 상품은 기업 토큰으로 냅니다. 토큰이 없으면 주문 창에서 '
                '기업 토큰(GEO 스타터 · 비즈니스 · 맥스)을 운영사 성균관컨설팅 결제 페이지(토스페이, 카드, 계좌이체)에서 바로 충전하고, 남는 토큰은 다른 기능에 그대로 씁니다.</p>' % (cls, "".join(out)))
    tail = '' if key == "credit" else ' 충전해 둔 토큰으로도 냅니다(상품 금액 100원 = 1토큰).'
    return '<div class="k-plans ds-plans%s">%s</div><p class="k-small k-vat">1토큰은 100원, 결제 금액은 %s. 결제는 운영사 성균관컨설팅 결제 페이지에서 토스페이, 카드, 계좌이체로 합니다.%s</p>' % (cls, "".join(out), c["vat"], tail)


# 12.0 토큰(AI 작성률 검사 · AI 휴머나이징). 글 검사, 요금, 개인용 페이지가 같은 칸을 씀.
# 13.2 단위 1토큰 = 100원. 서버 PASS 1.2 는 1크레딧 = 10원이라 여기 값 = 서버 PASS_.PRODUCTS · PASS_.CR 값 ÷ 10(사이트 am.js 가 서버 숫자를 바꿔 보여 줌)
TOKEN_WON = 100
CREDIT_COST = {"unit": (100, 0.3, 1.5), "pro": (100, 0.6, 3)}   # 2026.11.23 대표 '1.5배는 앞으로 결제분부터': 결과서 1,000자 3토큰(최소 1.5) · 휴머나이징 1,000자 6토큰(최소 3). 서버 AM서버.gs 1.4.0(새로 산 코드만, 그 전 코드는 2 · 4). 예전 메모 → (글자 수 단위, 토큰, 최소). 2026.11.21 밤 대표: 휴머나이징 1,000자 8 → 6 → 4토큰, AI 작성률 결과서(전체 검사 · PDF) 1,000자 2토큰, 무료 검사는 토큰 코드가 있어도 0. 600자 이하 검사 · 도우미는 0. 2026.11.19 대표 결정: 글자 수 단가를 새 값으로(서버 AM서버.gs 1.3.0 과 같게. 그 전에 만든 코드는 예전 값 그대로라 서버가 코드마다 비율 rm 을 알려 줌)
# 13.17(10.31) 개인 토큰 새 요금(대표): 월 구독 없이 한 번 충전, 많이 충전할수록 토큰당 가격이 낮아짐(더 드리는 토큰 없음, cr = base).
# 서버 AM서버.gs 1.2.0 lt · pl · pr · mx · assets/humanize.js PRODS · assets/tok.js PK 와 같게. save = 플러스(토큰당 약 66원)보다 토큰당 절약(%)
STRIKE_PM = True   # 13.41(2026.11.24 23:38 대표): 프로 · 맥스 정가 60,000원 · 120,000원 줄 그어 보임(라이트 · 플러스는 없음)
CREDITS = [
    {"id": "lt", "name": "라이트", "cr": 100, "base": 100, "price": 9900, "per": "99원", "who": "AI 작성률 낮추기, 미니멀하게", "doc": "레포트", "pg": 10},
    {"id": "pl", "name": "플러스", "cr": 350, "base": 350, "price": 19900, "per": "약 57원", "who": "AI 작성률 낮추기, 합리적으로", "doc": "레포트", "pg": 35},
    {"id": "pr", "name": "프로", "cr": 1000, "base": 1000, "price": 39900, "per": "약 40원", "who": "AI 작성률 낮추기, 더 효과적으로", "tag": "추천 요금제", "save": 30, "doc": "논문", "pg": 100},
    {"id": "mx", "name": "맥스", "cr": 2000, "base": 2000, "price": 69900, "per": "약 34원", "who": "반복 변환으로 AI 작성률 극한까지 낮추기", "tag": "최대 할인 혜택", "save": 40, "save_tx": "약 40%", "doc": "논문", "pg": 250},
]
# 13.31(2026.11.22 대표) 플러스 300 → 350 · 프로 750 → 1,000 · 맥스 1,500 → 2,000토큰(값은 그대로), 칸 설명 네 줄도 대표 문구로.
# 서버는 AM서버.gs 1.3.2 새 상품 pl2 · pr2 · mx2(아임웹 97 · 98 · 99). 예전 pl · pr · mx 코드는 산 토큰 그대로.
# 토큰당 값: 19,900 ÷ 350 = 56.9 · 39,900 ÷ 1,000 = 39.9 · 69,900 ÷ 2,000 = 34.95원. 플러스보다 29.8% · 38.5% 낮음(약 30% · 약 40%).
# 쪽수는 대표가 정한 10 · 30 · 80 · 200 을 토큰이 는 만큼 늘려 어림(10 · 35 · 100 · 250, 셈한 20 · 72 · 208 · 416쪽보다 적음)
# 13.24(11.12 대표) 충전 칸 쓰임은 '레포트 몇 편' 대신 '레포트(라이트 · 플러스) · 논문(프로 · 맥스) 검사와 휴머나이징 약 몇 페이지'(doc · pg, 대표가 정한 값).
# 기준: 1페이지 약 1,200자(공백 포함)를 무료로 검사하고 휴머나이징하면 4.8토큰(2026.11.21 밤 단가) → 셈한 값(20 · 62 · 156 · 312쪽)보다 적거나 같게 대표가 처음 정한 10 · 30 · 80 · 200쪽(11.19 에 절반으로 줄였던 것을 되돌림). assets/humanize.js PRODS doc · pg · PG_CHARS 와 같게
PAGE_CHARS = 1200


def credit_cost(kind, n):
    per, cr, mn = CREDIT_COST[kind]
    return round(max(mn, -(-n // per) * cr) + 1e-9, 1)


def tk(x):
    """토큰 수(소수 한 자리까지, 0.1토큰 = 10원)"""
    x = round(x + 1e-9, 1)
    i = int(x)
    d = int(round((x - i) * 10))
    return format(i, ",") + ("." + str(d) if d else "")


def won(x):
    return format(int(round(x * TOKEN_WON)), ",") + "원"


def report_cost():
    """레포트(3,000자) 한 편: 무료 검사 뒤 휴머나이징(13.30 검사는 토큰 코드가 있어도 무료)"""
    return round(credit_cost("pro", 3000), 1)


def page_cost():
    """13.24 1페이지(PAGE_CHARS 자): 검사와 휴머나이징 → 13.30 검사는 무료라 휴머나이징만"""
    return round(credit_cost("pro", PAGE_CHARS), 1)


def use_html(t):
    """13.24 충전 칸 쓰임 한 줄: pg 가 있으면 레포트 · 논문(doc) 약 몇 페이지, 없으면 레포트 몇 편. 적은 쪽수가 셈한 값을 넘으면 빌드를 멈춤(과장 막기)"""
    if t.get("pg"):
        if t["pg"] > t["cr"] / page_cost() + 1e-9:
            raise SystemExit("CREDITS %s: pg %s 가 셈한 쪽수(%.1f)보다 큽니다" % (t["id"], t["pg"], t["cr"] / page_cost()))
        return '%s 검사와 휴머나이징 <b>약 %s페이지</b>' % (t.get("doc", "논문"), format(t["pg"], ","))
    return '레포트(3,000자) 검사와 휴머나이징 <b>약 %s편</b>' % format(int(t["cr"] // report_cost()), ",")


def pack_html(t, root, mode="link", biz=False):
    """13.2 충전 칸 → 13.7: 값(원)은 적지 않고 토큰만. 이름 → 토큰(더 받는 토큰) → 쓰임 → 충전. 금액은 결제 단계(충전 창 · 결제 시트)에서 한 번만 보임.
    개인은 글 검사 페이지 충전 창, 기업은 결제 시트(성균관컨설팅 결제 페이지로)"""
    best = t.get("tag") or t.get("best")
    bonus = t["cr"] - t["base"]
    n = int(t["cr"] // report_cost())
    kind = "k-btn-p" if best == "추천" else "k-btn-l"
    label = "충전하기"
    if biz:
        btn = '<button class="k-btn %s" type="button" data-buy="%s">%s</button>' % (kind, t["id"], label)
    elif mode == "buy":
        btn = '<button class="k-btn %s" type="button" data-buy="%s">%s</button>' % (kind, t["id"], label)
    else:
        btn = '<a class="k-btn %s" href="%shumanize/#buy-%s">%s</a>' % (kind, root, t["id"], label)
    bn = ('<p class="bn"><b>+%s토큰</b> 더 드립니다</p>' % tk(bonus)) if bonus else '<p class="bn none">기본 충전</p>'
    if biz:
        use = t.get("use") or ('AI 마킹 스탠다드 <b>약 %s개월</b> 또는 레포트(3,000자) 검사와 휴머나이징 약 %s편' % (format(int(t["cr"] // (9900 // TOKEN_WON)), ","), format(n, ",")))
        nm = t["name"]
    else:
        use = use_html(t)
        nm = "휴머나이징 " + t["name"]
    return ('<article class="cr13-pack%s" id="pk-%s">%s<p class="nm">%s</p><h3>%s<small>토큰</small></h3>%s'
            '<p class="use">%s</p>%s</article>'
            % (" best" if best == "추천" else (" top" if best else ""), t["id"], ('<span class="tag">%s</span>' % best) if best else "", nm,
               tk(t["cr"]), bn, use, btn))


def pack17_html(t, root, mode="link"):
    """13.17 개인 충전 칸(새 요금): 배지 → 이름 · 쓰임 → 토큰 → 가격 · 토큰당 → 절약 → 레포트 몇 편 → 충전.
    프로(BEST 추천)는 파란 테두리, 맥스(최고 혜택)는 남색 테두리. mode 'buy': 그 자리에서 충전 창, 'link': 글 검사 페이지의 충전 창으로"""
    tag = t.get("tag", "")
    cls = " best" if (tag.startswith("BEST") or tag == "추천 요금제") else (" top" if tag else "")   # 13.40 배지 이름이 바뀌어도 프로는 파란 테두리
    n = int(t["cr"] // report_cost())
    kind = "k-btn-p" if cls == " best" else "k-btn-l"
    label = "토큰 충전하기"   # 13.40(2026.11.24 23:09 대표): 예전 "%s 충전하기" % 이름
    if mode == "buy":
        btn = '<button class="k-btn %s" type="button" data-buy="%s">%s</button>' % (kind, t["id"], label)
    else:
        btn = '<a class="k-btn %s" href="%shumanize/#buy-%s">%s</a>' % (kind, root, t["id"], label)
    sv = ('<p class="tk17-sv">플러스 대비 이용 단가 <b>%s 절감</b></p>' % (t.get("save_tx") or "%d%%" % t["save"])) if t.get("save") else ''   # 13.40 대표 문구(예전 '플러스 대비 토큰당 약 N% 절약')
    # 2026.11.22 대표: 카피휴먼처럼 프로 · 맥스는 같은 토큰을 플러스 단가로 샀을 때의 금액을 줄 그어 보여 줌(CSS 묶음은 그대로 두려고 style 속성으로)
    st = ('<s title="정가" style="font-size:14.5px;font-weight:600;color:#8A94A6;text-decoration-thickness:1.5px;font-variant-numeric:tabular-nums">'
          '<span class="k-sr">정가 </span>%s원</s>' % format({1000: 60000, 2000: 120000}.get(t["cr"]) or int(round(t["cr"] * 19900 / 350)), ",")) if t.get("save") else ''   # 2026.11.23 22:23 대표: 정가 60,000원 · 120,000원. 2026.11.24 고침: 이 조건(if t.get("save"))이 주석 안으로 들어가 라이트 '정가 5,686원' · 플러스 '정가 19,900원'까지 줄 그어 보였음 → 프로 · 맥스만
    st = st if STRIKE_PM else ''   # 13.40(2026.11.24 23:09 대표 '취소선 가격 삭제')로 잠시 뺐다가 13.41(23:38 대표 '프로랑 맥스는 취소선을 넣는게 좋을 것 같아 기존처럼 60,000 120,000')로 다시 보임
    return ('<article class="tk17-pack%s" id="pk-%s">%s<p class="nm"><b>%s</b><span>%s</span></p>'
            '<p class="tk"><b>%s</b><small>토큰</small></p><p class="pr"><b>%s원</b>%s<span>토큰당 %s</span></p>%s'
            '<p class="use">%s</p>%s</article>'
            % (cls, t["id"], ('<span class="tag">%s</span>' % tag) if tag else "", t["name"], t["who"],
               tk(t["cr"]), format(t["price"], ","), st, t["per"], sv, use_html(t), btn))


def credit_table_html():
    """13.17 상품별 구성(대표가 준 표): 상품 · 가격 · 제공 토큰 · 토큰당 가격 · 이용 안내"""
    rows = []
    for t in CREDITS:
        tag = t.get("tag", "")
        sv = ('<small class="tk17-sv">플러스 대비 이용 단가 %s 절감</small>' % (t.get("save_tx") or "%d%%" % t["save"])) if t.get("save") else ''
        rows.append('<tr%s><th scope="row">%s%s</th><td data-h="가격">%s원</td><td data-h="제공 토큰">%s토큰</td><td data-h="토큰당 가격"><span>%s%s</span></td><td data-h="이용 안내">%s</td></tr>'
                    % (' class="best"' if (tag.startswith("BEST") or tag == "추천 요금제") else (' class="top"' if tag else ''), t["name"], (' <em>%s</em>' % tag) if tag else '',
                       format(t["price"], ","), tk(t["cr"]), t["per"], sv, t["who"]))
    return ('<div class="tk17-cmp"><h3 class="k-h3">상품별 구성</h3><table class="tk17-tbl"><thead><tr><th scope="col">상품</th><th scope="col">가격</th>'
            '<th scope="col">제공 토큰</th><th scope="col">토큰당 가격</th><th scope="col">이용 안내</th></tr></thead><tbody>%s</tbody></table></div>') % "".join(rows)


def credit_guide_html():
    """13.17 이용 안내(대표 문구) + 쓰는 법 세 단계"""
    return ('<div class="tk17-guide"><div class="gd-t"><h3 class="k-h3">한 번 충전하고, 원하는 때 자유롭게 사용하세요</h3>'
            '<p>별도의 월 구독료 없이 충전한 토큰으로 AI 작성률 검사와 AI 휴머나이징을 이용할 수 있습니다. 충전 금액이 높을수록 토큰당 이용 가격이 낮아져 더욱 합리적으로 이용할 수 있습니다.</p></div>'
            '<ol class="gd-s"><li><b>1</b><span><strong>고르고 결제</strong>성균관컨설팅 결제 페이지에서 회원가입 없이 토스페이 · 카드</span></li>'
            '<li><b>2</b><span><strong>메일로 코드</strong>보통 1분 안에 token@aimarker.kr 에서 16자리 코드</span></li>'
            '<li><b>3</b><span><strong>바로 이어서</strong>메일의 버튼을 누르면 코드가 들어간 채로 열리고, 쓴 만큼만 빠집니다</span></li></ol></div>')


def credits_html(mode, root):
    """토큰 충전 칸 네 개(13.17 새 요금, 요금 페이지와 같은 칸). mode 'buy': 글 검사 페이지(그 자리에서 충전 창), 'link': 다른 페이지(글 검사 페이지의 충전 창으로)."""
    feat = ["모든 AI 검출 문장과 이유, 구간별 분석", "글 전체 AI 휴머나이징과 다른 버전", "결과상세내역서(PDF)", "내 문서 AI 작성률 낮추기"]
    allf = "".join('<li>%s<span>%s</span></li>' % (ico("check"), f) for f in feat)
    return ('<p class="tk17-unit"><b>월 구독 없이 한 번 충전</b><span>많이 충전할수록 토큰당 가격이 낮아집니다 · 1페이지(약 %s자) 검사와 휴머나이징 %s토큰</span></p><div class="tk17-packs">%s</div>'
            '<div class="cr-all"><b>어느 충전이든 똑같이 열립니다</b><ul>%s</ul></div>') % (format(PAGE_CHARS, ","), tk(page_cost()), "".join(pack17_html(t, root, mode=mode) for t in CREDITS), allf)


def credit_cost_html():
    u, pr = CREDIT_COST["unit"], CREDIT_COST["pro"]
    rows = [
        ("AI 작성률 결과서", "모든 문장의 색과 이유, 구간별 분석, 결과상세내역서(PDF)", "1,000자 %s토큰 · 100자 단위 · 600자 이하는 0토큰" % tk(u[1] * 1000 / u[0]), credit_cost("unit", 3000)),
        ("AI 휴머나이징", "글 전체, 바꾼 이유, 다른 버전, 바꾸기 전후 AI 작성률", "1,000자 %s토큰 · 100자 단위, 최소 %s토큰" % (tk(pr[1] * 1000 / pr[0]), tk(pr[2])), credit_cost("pro", 3000)),
        ("문장 도우미 · 짧은 다시 검사", "600자 이하 문장 고쳐 쓰기, 문장 후보 2개, 고친 문단 다시 검사", "빠지지 않음(토큰이 남아 있을 때)", 0),
        ("무료 검사", "글 전체(20만 자까지) AI 작성률과 판정, 근거, 가장 뚜렷한 문장 2개, 휴머나이징 첫 문단", "누구나 무료(토큰 코드가 있어도 빠지지 않음)", 0),
    ]
    tr = "".join('<tr><th scope="row">%s<small>%s</small></th><td data-h="빠지는 토큰">%s</td><td data-h="3,000자 글이면">%s</td></tr>'
                 % (a, b, c, ("%s토큰" % tk(d)) if d else "0토큰") for a, b, c, d in rows)
    return ('<table class="k-table cr-cost"><thead><tr><th scope="col">하는 일</th><th scope="col">빠지는 토큰</th><th scope="col">3,000자 글이면</th></tr></thead><tbody>%s</tbody></table>'
            '<p class="k-small cr-note">글자 수(공백 포함)만큼 100자 단위로 빠지고, 처리하지 못한 요청은 빠지지 않습니다. 남은 토큰은 사라지지 않고 다음에 이어서 쓰며, 모자라면 같은 코드에 충전합니다. '
            '이용 조건은 <a href="{{root}}terms/#pass">이용약관</a>을 따릅니다.</p>') % tr


def credit_packs_html(root):
    """13.2 토큰 충전 칸: [개인 · 학생 | 회사 · 기관 · 학교] 탭(assets/tok.js). 스크립트가 없으면 두 묶음이 모두 보임.
    개인: 부가세 포함, 글 검사 페이지 충전 창. 회사: 부가세 별도, 세금계산서, 결제 시트"""
    pgn = ('<p class="tk17-pgn rep">한 번의 변환으로 부족하다면 다시 변환해 보세요. 여러 문서의 AI 작성률을 낮추거나 추가 변환을 원하시는 분께는 프로와 맥스 요금제를 추천합니다.</p>'
           '<p class="tk17-pgn">절감률은 플러스의 이용 단가(토큰당 약 57원)와 비교한 값이고, 줄 그은 금액은 정가입니다.</p>')   # 13.40(2026.11.24 23:09 대표 문구, '충분하지 않다면' → '부족하다면'). 예전: 반복 변환할수록 … 극한까지 줄여보세요 / 절약률 … 줄 그은 금액은 정가   # 2026.11.22 카피휴먼과 같게   # 13.31 대표: 쪽수 기준 설명 대신 반복 변환 안내를 조금 크게
    me = '<div class="tk17-packs">%s</div>%s%s%s' % ("".join(pack17_html(t, root) for t in CREDITS), pgn, credit_table_html(), credit_guide_html())   # 13.17 새 요금 칸 + 상품별 구성 + 이용 안내
    biz = []
    for t in CATALOG["credit"]["tiers"]:
        if not t.get("m"):
            biz.append('<article class="cr13-pack ent" id="pk-ent"><p class="nm">맞춤</p><h3>견적</h3><p class="bn none">기관 계약 · 연간 충전</p>'
                       '<p class="use">필요한 만큼 맞춰 충전, 전용 API 한도, 계약서 · %s</p><a class="k-btn k-btn-l" href="%s%s">견적 받기</a></article>' % (t["who"], root, t["href"].replace("&", "&amp;")))
        else:
            biz.append(pack_html(t, root, biz=True))
    return ('<div class="tk-seg" role="tablist" aria-label="누가 쓰나요">'
            '<button type="button" role="tab" id="tkTabMe" aria-controls="tkPanMe" aria-selected="true"><b>개인 고객</b><small>개인, 학생, 프리랜서</small></button>'
            '<button type="button" role="tab" id="tkTabBiz" aria-controls="tkPanBiz" aria-selected="false"><b>기업 및 기관 고객</b><small>기업, 공공기관, 교육기관</small></button></div>'
            '<div class="tk-pan tk17-pan" id="tkPanMe" role="tabpanel" aria-labelledby="tkTabMe">%s</div>'
            '<div class="cr13-packs tk-pan" id="tkPanBiz" role="tabpanel" aria-labelledby="tkTabBiz">%s</div>') % (me, "".join(biz))


def credit_rates_html(root):
    """13.2 토큰 가격표: 모든 기능을 같은 토큰으로(1토큰 100원, 기업 상품은 부가세 별도 금액 ÷ 100)"""
    def tier(key, tid):
        for t in CATALOG[key]["tiers"]:
            if t["id"] == tid:
                return t
        raise KeyError(tid)
    def crs(t):   # 13.7 토큰만(값은 결제 단계에서)
        n = format(t["m"] // TOKEN_WON, ",")
        if t.get("per") == "월":
            return '월 %s토큰' % n, ('12개월 %s토큰' % format(t["y"] // TOKEN_WON, ",")) if t.get("y") else ''
        return '%s토큰' % n, '1회' if t.get("per") == "1회" else ''
    def wont(s):   # '980,000원' → 토큰 수
        return format(int(re.sub(r"[^0-9]", "", s)) // TOKEN_WON, ",")
    def buy(tid, label=None):
        if label is None:   # 13.10 결제 페이지(아임웹 상품)가 있으면 '결제하기', 없으면 '주문하기'(13.11c 시트가 기업 토큰 충전 · 토큰 코드로 열림)
            label = "결제하기" if any(SHOP_IDX.get(tid + s) for s in ("", "-m", "-y")) else "주문하기"
        return '<button class="k-btn k-btn-l k-btn-s" type="button" data-buy="%s">%s</button>' % (tid, label)
    def link(h, label):
        return '<a class="k-btn k-btn-l k-btn-s" href="%s%s">%s</a>' % (root, h, label)
    rows = []
    def grp(name):
        rows.append('<tr class="grp"><th colspan="4" scope="colgroup">%s</th></tr>' % name)
    def row(name, sub, what, cr, crsub, go, free=False):
        rows.append('<tr><th scope="row">%s%s</th><td>%s</td><td class="cr%s">%s%s</td><td class="go">%s</td></tr>'
                    % (name, ('<small>%s</small>' % sub) if sub else '', what, " free" if free else "", cr, ('<small>%s</small>' % crsub) if crsub else '', go))
    u, pr = CREDIT_COST["unit"], CREDIT_COST["pro"]
    grp("글 검사와 다듬기")
    row("AI 작성률 결과서", "레포트, 논문, 자기소개서, 원고 · 무료 검사 다음", "모든 문장의 AI 검출과 이유, 구간별 분석, 결과상세내역서(PDF)", "1,000자 %s토큰" % tk(u[1] * 1000 / u[0]), "3,000자 글이면 %s토큰 · 600자 이하는 0토큰" % tk(credit_cost("unit", 3000)), link("humanize/", "검사하기"))
    row("AI 휴머나이징", "글 전체를 자연스럽게", "바꾼 곳과 이유, 다른 버전, 바꾸기 전후 AI 작성률, 같은 형식 파일로 받기", "1,000자 %s토큰" % tk(pr[1] * 1000 / pr[0]), "3,000자 글이면 %s토큰 · 최소 %s토큰" % (tk(credit_cost("pro", 3000)), tk(pr[2])), link("humanize/", "다듬기"))
    row("문장 도우미, 짧은 다시 검사", "600자 이하", "문장 고쳐 쓰기, 문장 후보 2개, 고친 문단 다시 검사", "0토큰", "토큰이 남아 있을 때", "", True)
    row("무료 검사", "가입 없이 · 토큰 코드가 있어도", "글 전체(20만 자까지) AI 작성률과 판정, 근거, 가장 뚜렷한 문장 2개, 휴머나이징 첫 문단", "무료", "", link("humanize/", "무료로 검사"), True)
    grp("AI 마킹")
    row("사이트 AI 마킹", "사이트 1개", "코드 한 줄로 자동 AI 마크, 근거 창, AI 마킹 안내 창, 점검 모드", "무료", "", link("site/", "설치하기"), True)
    t = tier("label", "label-standard"); a, b = crs(t)
    row("AI 마킹 스탠다드", "1인 사업자, 소상공인", "설치는 저희가, 등록 사이트 확인 페이지, 매달 리포트, 서명 마크에 회사 이름", a, b, buy("label-standard"))
    t = tier("label", "label-business"); a, b = crs(t)
    row("AI 마킹 비즈니스", "사이트 3개", "설치와 위치 규칙 설정은 저희가, 매주 누락 점검, 사내 가이드, API 대량 발급과 감사 기록", a, b, buy("label-business"))
    row("파일 AI 마킹", "이미지, 영상, 문서", "보이는 AI 마크와 파일 속 기록, 서명 마크(웹 도구), 폴더 연결, 공유하기", "무료", "", link("mark/", "마크 넣기"), True)
    row("API 마크 발급, 확인", "서비스와 AI 에이전트", "서명 마크 발급과 서버 확인(체험 키는 3일 동안 50회)", "발급 100건 50토큰", "확인 100건 10토큰 · 마크 확인 페이지는 무료", link("developers/#key", "키 받기"))
    t = tier("service", "service-starter"); a, b = crs(t)
    row("AI 서비스 마킹 스타터", "생성형 AI 서비스", "결과물 서명 마크 월 1만 건, 사전 고지 문구, 내려받기 안내 창", a, b, buy("service-starter"))
    t = tier("service", "service-growth"); a, b = crs(t)
    row("AI 서비스 마킹 그로스", "이용자가 빠르게 느는 서비스", "월 10만 건, 제31조 표시 정책 문서, 감사 기록과 분기 보고서", a, b, buy("service-growth"))
    grp("기업 AI 검색 등록(병원 · 네일샵 · 카페 · 학원 등)")
    row("기업 AI 검색 진단", "업종 · 브랜드 정보", "AI 검색 준비도, 손님 질문에 답할 수 있는지, AI 브랜드 페이지 · 구조화 데이터 만들기", "무료", "", link("local/", "진단하기"), True)
    for tid in ("local-basic", "local-year"):
        t = tier("local", tid); a, b = crs(t)
        row(t.get("full", t["name"]), t["who"], ", ".join(t["feat"][:3]), a, b, buy(tid))
    grp("AI 검색 노출 최적화")
    row("AI 검색 노출 진단", "주소 하나", "100점 진단, AI 크롤러 17종, 고칠 코드, 경쟁사와 나란히", "무료", "", link("geo/", "진단하기"), True)
    for tid, nm in (("geo-lite", "라이트 세팅"), ("geo-standard", "스탠다드 세팅"), ("geo-pro", "프로 세팅")):
        t = tier("geo", tid); a, b = crs(t)
        row("AI 검색 " + nm, t["who"], ", ".join(t["feat"][:3]), a, b, buy(tid))
    for tid in ("geocare-care", "geocare-grow"):
        t = tier("geocare", tid); a, b = crs(t)
        row(t["name"], t["who"], ", ".join(t["feat"][:2]), a, b, buy(tid))
    bd = BUNDLES[0]
    row(bd["name"], "함께 사면", " + ".join(bd["feat"]), "%s토큰" % format(bd["m"] // TOKEN_WON, ","), "따로 사면 %s토큰" % wont(bd["was"]), buy(bd["id"]))
    grp("추가 옵션")
    for t in CATALOG["addon"]["tiers"]:
        a, b = crs(t)
        row(t["name"], t["who"], ", ".join(t["feat"]), a, b, buy(t["id"], "주문하기"))
    return ('<table class="cr13-rates"><caption>기업 상품은 부가세 별도 금액 100원을 1토큰으로 셉니다(9,900원 = 99토큰). 개인 충전은 많이 충전할수록 토큰당 가격이 낮아집니다. 대량 처리, 기관 계약 같은 맞춤은 견적으로 합니다.</caption>'
            '<thead><tr><th scope="col">기능</th><th scope="col">받는 것</th><th scope="col">토큰</th><th scope="col"><span class="k-sr">바로 하기</span></th></tr></thead><tbody>%s</tbody></table>') % "".join(rows)


def products_js():
    d = {"shop": SHOP_URL, "idx": SHOP_IDX, "items": {}}
    for key, c in CATALOG.items():
        for t in c["tiers"]:
            if t.get("m"):
                d["items"][t["id"]] = {"name": t.get("full") or ("%s %s" % (c["name"], t["name"]) if t["name"] != c["name"] else t["name"]), "group": c["name"], "who": t["who"], "m": t["m"], "y": t.get("y", 0), "per": t.get("per", ""), "vat": c["vat"], "feat": t["feat"][:4]}
                if t.get("cr"):
                    d["items"][t["id"]]["cr"] = t["cr"]   # 13.11c 기업 토큰 충전 칸(결제 시트가 상품에 맞는 충전을 고름)
    for b in BUNDLES:
        d["items"][b["id"]] = {"name": b["name"], "group": "묶음", "who": b["who"], "m": b["m"], "y": 0, "per": "1회", "vat": "부가세 별도", "feat": b["feat"]}
    return "/* AIMarker 상품 · 요금(빌드에서 만듦: _src/build.py CATALOG) */\nwindow.AMP = " + json.dumps(d, ensure_ascii=False) + ";\n"


# 옮긴 주소(2.0 → 3.0): 베타 → 파일럿, 작동 방식 → 제품
REDIRECTS = [("beta/", "contact/"), ("pilot/", "contact/"), ("how/", "product/"), ("mcp/", "developers/#mcp"), ("image/", "mark/")]
# 마크 서명 공개키(서버 am.pubkey 와 같은 값. 서버가 스스로 만든 키, 비밀 키는 서버 밖으로 나오지 않음)
MARK_KEYS = [{"kty": "OKP", "crv": "Ed25519", "x": "f8ScGR_YTCKQif8XsQfKf3X8rw50AQBoVmkDHTf3DA4", "kid": "amk1-9cd86d9e6324", "use": "sig", "alg": "EdDSA", "since": "2026-10-31"},   # 2026.10.31 AIMarker 서버 분리(moistener22) 뒤 새 서명 키
             {"kty": "OKP", "crv": "Ed25519", "x": "XdbkQ_O_R4Aq19ugDnJVpMcCX5OYPAV1NobuLhL-AEA", "kid": "amk1-f4e2e03c4c04", "use": "sig", "alg": "EdDSA", "since": "2026-10-16"}]   # 그 전 마크(옛 서버 키, 계속 확인)

ICONS = {
    "share": '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.59 13.51 6.83 3.98"/><path d="m15.41 6.51-6.82 3.98"/>',
    "phone": '<rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M12 18h.01"/>',
    "monitor": '<rect width="20" height="14" x="2" y="3" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "arrow": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "copy": '<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
    "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
    "folder": '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
    "upload": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/>',
    "building": '<rect width="16" height="20" x="4" y="2" rx="2"/><path d="M9 22v-4h6v4"/><path d="M8 6h.01"/><path d="M16 6h.01"/><path d="M12 6h.01"/><path d="M12 10h.01"/><path d="M12 14h.01"/><path d="M16 10h.01"/><path d="M16 14h.01"/><path d="M8 10h.01"/><path d="M8 14h.01"/>',
    "cap": '<path d="M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0z"/><path d="M22 10v6"/><path d="M6 12.5V16a6 3 0 0 0 12 0v-3.5"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "chat": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    "printer": '<path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><path d="M6 9V3a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v6"/><rect x="6" y="14" width="12" height="8" rx="1"/>',
    "lock": '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "code": '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "scale": '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    "megaphone": '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    "plug": '<path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "radar": '<path d="M19.07 4.93A10 10 0 0 0 6.99 3.34"/><path d="M4 6h.01"/><path d="M2.29 9.62A10 10 0 1 0 21.31 8.35"/><path d="M16.24 7.76A6 6 0 1 0 8.23 16.67"/><path d="M12 18h.01"/><path d="M17.99 11.66A6 6 0 0 1 15.77 16.67"/><circle cx="12" cy="12" r="2"/><path d="m13.41 10.59 5.66-5.66"/>',
    "tag": '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/>',
    "ledger": '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H19a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H6.5a1 1 0 0 1 0-5H20"/><path d="m9 9.5 2 2 4-4"/>',
    "eye": '<path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/>',
    "flag": '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><path d="M4 22v-7"/>',
    "sliders": '<path d="M21 4h-7"/><path d="M10 4H3"/><path d="M21 12h-9"/><path d="M8 12H3"/><path d="M21 20h-5"/><path d="M12 20H3"/><path d="M14 2v4"/><path d="M8 10v4"/><path d="M16 18v4"/>',
    "store": '<path d="m2 7 4.41-4.41A2 2 0 0 1 7.83 2h8.34a2 2 0 0 1 1.42.59L22 7"/><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M15 22v-4a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v4"/><path d="M2 7h20"/><path d="M22 7v3a2 2 0 0 1-2 2a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 16 12a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 12 12a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 8 12a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 4 12a2 2 0 0 1-2-2V7"/>',
    "refresh": '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
    "plus": '<path d="M5 12h14"/><path d="M12 5v14"/>',
    "inbox": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "approve": '<path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
    "send": '<path d="M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z"/><path d="m21.854 2.147-10.94 10.939"/>',
    "user": '<circle cx="12" cy="8" r="5"/><path d="M20 21a8 8 0 0 0-16 0"/>',
    "badge": '<path d="M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76Z"/><path d="m9 12 2 2 4-4"/>',
    "palette": '<circle cx="13.5" cy="6.5" r=".5" fill="currentColor"/><circle cx="17.5" cy="10.5" r=".5" fill="currentColor"/><circle cx="8.5" cy="7.5" r=".5" fill="currentColor"/><circle cx="6.5" cy="12.5" r=".5" fill="currentColor"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/>',
    "trend": '<path d="M16 7h6v6"/><path d="m22 7-8.5 8.5-5-5L2 17"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "calc": '<rect width="16" height="20" x="4" y="2" rx="2"/><line x1="8" x2="16" y1="6" y2="6"/><line x1="16" x2="16" y1="14" y2="18"/><path d="M16 10h.01"/><path d="M12 10h.01"/><path d="M8 10h.01"/><path d="M12 14h.01"/><path d="M8 14h.01"/><path d="M12 18h.01"/><path d="M8 18h.01"/>',
    "video": '<path d="m16 13 5.223 3.482a.5.5 0 0 0 .777-.416V7.87a.5.5 0 0 0-.752-.432L16 10.5"/><rect x="2" y="6" width="14" height="12" rx="2"/>',
    "cpu": '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>',
    "sparkle": '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>',
    "fingerprint": '<path d="M12 10a2 2 0 0 0-2 2c0 1.02-.1 2.51-.26 4"/><path d="M14 13.12c0 2.38 0 6.38-1 8.88"/><path d="M17.29 21.02c.12-.6.43-2.3.5-3.02"/><path d="M2 12a10 10 0 0 1 18-6"/><path d="M2 16h.01"/><path d="M21.8 16c.2-2 .131-5.354 0-6"/><path d="M5 19.5C5.5 18 6 15 6 12a6 6 0 0 1 .34-2"/><path d="M8.65 22c.21-.66.45-1.32.57-2"/><path d="M9 6.8a6 6 0 0 1 9 5.2v2"/>',
    "branch": '<line x1="6" x2="6" y1="3" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
    "flow": '<rect width="8" height="8" x="3" y="3" rx="2"/><path d="M7 11v4a2 2 0 0 0 2 2h4"/><rect width="8" height="8" x="13" y="13" rx="2"/>',
    "db": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/>',
    "server": '<rect width="20" height="8" x="2" y="2" rx="2" ry="2"/><rect width="20" height="8" x="2" y="14" rx="2" ry="2"/><line x1="6" x2="6.01" y1="6" y2="6"/><line x1="6" x2="6.01" y1="18" y2="18"/>',
    "key": '<path d="m15.5 7.5 2.3 2.3a1 1 0 0 0 1.4 0l2.1-2.1a1 1 0 0 0 0-1.4L19 4"/><path d="m21 2-9.6 9.6"/><circle cx="7.5" cy="15.5" r="5.5"/>',
    "card": '<rect width="20" height="14" x="2" y="5" rx="2"/><path d="M2 10h20"/>',
    "receipt": '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8"/><path d="M12 17.5v-11"/>',
    "bars": '<line x1="12" x2="12" y1="20" y2="10"/><line x1="18" x2="18" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="16"/>',
    "dash": '<rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/>',
    "scanx": '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><circle cx="12" cy="12" r="3"/><path d="m16 16-1.9-1.9"/>',
    "scroll": '<path d="M15 12h-5"/><path d="M15 8h-5"/><path d="M19 17V5a2 2 0 0 0-2-2H4"/><path d="M8 21h12a2 2 0 0 0 2-2v-1a1 1 0 0 0-1-1H11a1 1 0 0 0-1 1v1a2 2 0 1 1-4 0V5a2 2 0 1 0-4 0v2a1 1 0 0 0 1 1h3"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "mail": '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "hash": '<line x1="4" x2="20" y1="9" y2="9"/><line x1="4" x2="20" y1="15" y2="15"/><line x1="10" x2="8" y1="3" y2="21"/><line x1="16" x2="14" y1="3" y2="21"/>',
    "webhook": '<path d="M18 16.98h-5.99c-1.1 0-1.95.94-2.48 1.9A4 4 0 0 1 2 17c.01-.7.2-1.4.57-2"/><path d="m6 17 3.13-5.78c.53-.97.1-2.18-.5-3.1a4 4 0 1 1 6.89-4.06"/><path d="m12 6 3.13 5.73C15.66 12.7 16.9 13 18 13a4 4 0 0 1 0 8"/>',
    "cloud": '<path d="M12 13v8"/><path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/><path d="m8 17 4-4 4 4"/>',
    "rocket": '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>',
    "check2": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "dot": '<circle cx="12" cy="12" r="4" fill="currentColor"/>',
    "home": '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h5v-6h4v6h5V9.5"/>',
    "pen": '<path d="m9 11-6 6v3h9l3-3"/><path d="m22 12-4.6 4.6a2 2 0 0 1-2.8 0l-5.2-5.2a2 2 0 0 1 0-2.8L14 4"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
}
SPARK = '<path d="M12 2.5l1.9 5.2a3 3 0 0 0 1.8 1.8L21 11.4l-5.3 1.9a3 3 0 0 0-1.8 1.8L12 20.5l-1.9-5.4a3 3 0 0 0-1.8-1.8L3 11.4l5.3-1.9a3 3 0 0 0 1.8-1.8z" fill="currentColor"/>'
# 9.1 로고 '지문'(2026.10.19): 지문 심볼 + 워드마크(AI 지문 블루 · Marker 네이비). 파일은 assets/brand/
LOGO_W, LOGO_H = 413.17, 100.0   # 가로형 로고 비율(aimarker-logo.svg viewBox)


def logo_img(root, dark=False):
    """심볼만(작업 공간 · 승인 · 관리 화면의 {{logo}}, 어두운 바탕은 {{logo_dk}})"""
    return '<img src="%sassets/brand/aimarker-symbol%s.svg?v=%s" alt="" width="26" height="30">' % (root, "-dark" if dark else "", VER)


LOGO = ""   # 예전 이름(쓰지 않음, {{logo}} 는 logo_img 로 바뀜)

# 한국AI윤리위원회 상징(인증 기업 표시용, 8.0). 밝은 바탕 · 어두운 바탕 두 가지
def kaiec_badge(dark=False, lg=False, root=""):
    """13.4f 한국AI윤리위원회 마크(2026.10.24 대표가 준 원 모양 엠블럼, 바깥은 투명 PNG 256px). 예전 저울 · 문양 SVG 는 쓰지 않음"""
    # 13.10 접근성: 보이는 글이 그대로 접근 이름이 되게(aria-label 없이), 새 창 안내는 화면 낭독기용 글. 그림은 128px WebP(바깥 투명)
    return ('<a class="x-kaiec%s%s" href="https://kaiec.kr/" target="_blank" rel="noopener">'
            '<img src="%sassets/brand/kaiec-mark-128.webp?v=%s" width="64" height="64" alt="" loading="lazy" decoding="async">'
            '<span><b>한국AI윤리위원회 인증 기업</b><small>KOREA AI ETHICS COMMITTEE</small></span><span class="k-sr">(위원회 누리집, 새 창)</span></a>'
            % (" dk" if dark else "", " lg" if lg else "", root, VER))


# 메뉴(9.0, 2026.10.18): 제품 · 기업용 · 기술 · 요금 · 회사. 펼침은 제품 하나, 휴대폰은 아래 탭(앱처럼)
PRODUCTS = [("label/", "fingerprint", "AI 마킹", "코드 한 줄로 사이트 속 AI 생성물에 AI 마크 자동 부착"),
            ("mark/", "badge", "파일 AI 마킹", "이미지 · 영상 · 문서에 AI 마크와 출처 기록"),
            ("geo/", "globe", "AI 검색 노출 최적화", "ChatGPT · 제미나이 · 네이버 AI 브리핑이 우리를 찾고 추천하게"),
            ("local/", "store", "기업 AI 검색 등록", "병원 · 매장 · 학원, 손님이 AI에게 물을 때 우리 브랜드가 나오게"),
            ("humanize/", "pen", "AI 휴머나이징 · AI 작성률 검사", "레포트 · 논문 · 자기소개서의 AI 말버릇을 사람 말투로"),
            ("commerce/", "store", "AI 커머스 엔진", "AI 쇼핑이 읽는 상품 데이터와 상품 피드"),
            ("compliance/", "shield", "AI 컴플라이언스", "출고 전 점검, 광고주 승인, 감사 기록"),
            ("label/#service", "code", "AI 서비스 마킹", "AI 서비스 결과물마다 AI 마크를 자동으로(API · SDK · MCP)")]
# 12.0 메뉴: 개인(AI 휴머나이징)은 맨 앞 단독 메뉴, 기업용 제품은 펼침 하나로
MENU_GROUPS = [("마킹과 검색", [("label/", "fingerprint", "AI 마킹", "코드 한 줄로 사이트 속 AI 생성물에 AI 마크"),
                          ("local/", "store", "기업 AI 검색 등록", "병원 · 매장 · 학원, AI가 우리 브랜드를 정확히 알게"),
                          ("mark/", "badge", "파일 AI 마킹", "이미지 · 영상 · 문서에 AI 마크와 출처 기록"),
                          ("geo/", "globe", "AI 검색 노출 최적화", "ChatGPT · 네이버 AI 브리핑이 우리를 찾게"),
                          ("label/#service", "code", "AI 서비스 마킹", "AI 서비스 결과물마다 자동 마킹")]),
               ("운영과 관리", [("commerce/", "store", "AI 커머스 엔진", "AI 쇼핑이 읽는 상품 데이터와 피드"),
                            ("compliance/", "shield", "AI 컴플라이언스", "출고 전 점검, 승인, 감사 기록"),
                            ("report/", "file", "일괄 확인 리포트", "여러 파일의 AI 마크 상태를 한 번에"),
                            ("m/", "search", "마크 확인", "받은 마크가 진짜인지 확인")]),
               ("시작하기", [("business/", "building", "기업용 한눈에", "필요한 일로 고르는 제품과 요금"),
                          ("site/", "rocket", "설치 마법사", "AI 마킹을 무료로 설치"),
                          ("developers/", "code", "API · SDK · MCP", "서비스와 AI 에이전트에 연결"),
                          ("pricing/#credits", "card", "토큰 충전", "상담 없이, 토큰 코드 하나로 모든 기능")])]
# 13.12(10.28) 검색어 안내 페이지(맨 위 검사 도구 + 한 줄 답 + 자주 묻는 질문). '이런 검색으로 오셨나요?' 칩 · 휴대폰 메뉴 · 바닥글 · /humanize/ 안내 모음이 모두 이 목록을 씀.
#   (주소, key, 이름, 한 줄 설명, 휴대폰 메뉴에 넣을지, 칩 이름). 글은 _src/tools/lp138_a.py · lp138_b.py · lp138_c.py · lp138_d.py
#   13.12c(10.30) 지피티킬러 낮추기 · 직접 쓴 글이 AI로 나왔을 때 · AI 검사기 우회 대신 고쳐 쓰기를 더함(우회 안내는 휴대폰 메뉴에 넣지 않음)
GUIDES = [("ai-rate/", "ai-rate", "AI 작성률 낮추기 · AI 낮추는 방법", "AI 패턴을 찾아 그 문장만 사람 문장으로", True, "AI 작성률 낮추기"),
          ("copykiller/", "copykiller", "카피킬러 AI 낮추기 · 표절률 낮추기", "AI 패턴 문장과 표절률을 나눠 고치는 순서", True, "카피킬러 AI 낮추기"),
          ("gptkiller/", "gptkiller", "GPT킬러 · 지피티킬러 낮추기", "GPT킬러 점수, 잡힌 문장만 다시 쓰는 순서", True, "GPT킬러 낮추기", "GPT킬러 낮추기 · 지피티킬러 낮추기"),
          ("ai-detector/", "ai-detector", "GPT킬러 · AI 탐지기 대비", "탐지기가 보는 패턴과 고쳐 쓰는 법", True, "GPT킬러 · AI 탐지기"),
          ("ai-plagiarism/", "ai-plagiarism", "AI 표절률 낮추기", "챗GPT 표절률이 출처로 안 내려가는 까닭", True, "AI 표절률 낮추기", "AI 표절 검사 · AI 표절률 낮추기 · AI 표절 낮추기"),
          ("ai-tone/", "ai-tone", "챗GPT · AI 티 안 나게 하는 법", "한국어 글의 AI 티 7가지와 고친 예", True, "챗GPT 티 안 나게"),
          ("humanizer/", "humanizer", "AI 휴머나이저 · AI 글 인간화", "뜻은 그대로, AI 말버릇만 바꿉니다", False, "AI 휴머나이저", "AI 휴머나이저 · 휴먼라이저 · 휴먼나이저 · AI 글 인간화"),
          ("false-positive/", "false-positive", "직접 쓴 글이 AI로 나왔을 때", "GPT킬러 오탐, 이력 챙기기와 고쳐 쓰기", True, "직접 쓴 글 오탐"),
          ("ai-bypass/", "ai-bypass", "AI 탐지 · 검사기 우회 대신 고쳐 쓰기", "우회 꼼수가 남기는 흔적과 AI 패턴 줄이기", False, "AI 탐지 우회"),
          ("prompt/", "prompt", "AI 작성률 낮추는 프롬프트", "복사해 쓰는 예시 다섯 가지와 한계", True, "휴머나이징 프롬프트"),
          ("resume/", "resume", "자기소개서 AI 검사", "서류에서 걸러지기 전에 문항별로", True, "자기소개서 AI 검사"),
          ("academic/", "academic", "레포트 · 논문 AI 검사", "한글 · 워드 · PDF 그대로, 각주는 그대로", True, "레포트 · 논문 · 과제"),
          ("ai-check/", "ai-check", "AI 작성률 검사 · AI 검사기 무료", "가입 없이 글 전체, 뚜렷한 문장부터", False, "AI 작성률 검사")]
GUIDE_KEYS = [g[1] for g in GUIDES]
# 13.43(2026.11.25 밤 대표 '휴먼라이저, 휴먼나이저, ai 표절 검사, ai 표절 낮추기, gpt킬러 낮추기 추가'): 일곱째 값이 있으면 바닥글 'AI 글 검사 안내' 와 /humanize/ 안내 모음에 그 이름(검색어를 더한 이름). 휴대폰 메뉴 · 칩은 예전 이름 그대로
def guide_label(g): return g[6] if len(g) > 6 and g[6] else g[2]
B2C_MENU = ([("humanize/", "AI 작성률 검사 · 휴머나이징", "글이나 한글 · 워드 · PDF 파일을 넣고 바로 확인")] + [(g[0], g[2], g[3]) for g in GUIDES if g[4]] +
            [("personal/", "개인용 한눈에", "학생 · 취업 준비생 · 창작자"), ("proof/", "AI 활용 증빙서", "어떤 AI를 어디에 사용했는지 정리")])
NAV = [("humanize/", "AI 휴머나이징"), ("label/", "AI 마킹"), ("local/", "기업 AI 검색 등록"), ("products", "기업용"), ("pricing/", "요금"), ("company/", "회사")]   # 13.9 '개발자'는 기업용 펼침 · 바닥글로, 그 자리에 기업 AI 검색 등록
LOCAL_KEYS = ["local", "local-clinic", "local-dental", "local-kmed", "local-derma", "local-vet", "local-nail", "local-hair", "local-beauty", "local-cafe", "local-restaurant", "local-academy", "local-fitness", "local-realty", "local-office", "local-interior", "local-stay", "local-shop"]
PRODUCT_PAGE_KEYS = ["label", "site", "v", "mark", "mcheck", "m", "geo", "geo-setup", "seo-setup", "geo-marketing", "commerce", "compliance", "report", "check", "scan", "verify", "creators", "product", "app", "business", "contact"]
B2C_KEYS = ["humanize", "personal", "proof"] + GUIDE_KEYS   # 13.8 검색 수요 안내 페이지도 개인용 메뉴
NAV_KEY = {"humanize/": B2C_KEYS, "label/": ["label", "site", "v", "mark", "mcheck", "m"], "local/": LOCAL_KEYS, "pricing/": ["pricing"], "developers/": ["developers"], "company/": ["company", "brand", "technology", "trust", "guide"]}
TABS = [("", "home", "홈", ["home"]), ("humanize/", "pen", "휴머나이징", B2C_KEYS),
        ("label/", "fingerprint", "AI 마킹", ["label", "site", "v", "mark", "mcheck", "m"]),
        ("local/", "store", "기업 등록", LOCAL_KEYS),
        ("pricing/", "card", "토큰", ["pricing"])]


# 13.0 우리 사이트의 'AI 마킹' 단추: 소개 페이지는 넓은 화면에서 왼쪽 아래에 떠 있고, 입력 · 도구 화면은 가리지 않게 바닥글 안에 둠
NOTICE_INLINE_KEYS = set(LOCAL_KEYS) | set(GUIDE_KEYS) | {"humanize", "mark", "mcheck", "m", "site", "check", "scan", "report", "proof", "v", "verify", "contact", "adminpass", "approve", "app", "404", "terms", "privacy"}


def guide_chips(root):
    """13.12 '이런 검색으로 오셨나요?' 칩(첫 화면 · /humanize/ · 안내 페이지 머리 아래). 지금 페이지 칩은 k.js 가 aria-current 로 어둡게"""
    return ('<nav class="lp-links" aria-label="검색으로 많이 찾는 안내"><div class="k-wrap"><p class="lp-links-k">이런 검색으로 오셨나요?</p><div class="lp-chips">%s</div></div></nav>'
            % ("".join('<a href="%s%s">%s</a>' % (root, g[0], g[5]) for g in GUIDES if g[1] not in CHIP_SKIP)
               + "".join(('<a href="%s" target="_blank" rel="noopener">%s<span class="k-sr"> (새 창)</span></a>' % (u, t)) if u.startswith("http")
                         else '<a href="%s%s">%s</a>' % (root, u, t) for u, t in CHIP_EXTRA)))


# 13.29(11.21) 대표 요청: '이런 검색으로 오셨나요?' 칩 둘째 줄에 검색어 칩을 더함(칩 줄에만, 안내 모음 · 바닥글 · 휴대폰 메뉴에는 넣지 않음).
#   (주소, 칩 이름). 바깥 주소는 새 창. 'AI 작성률 낮추기' · 'AI 휴머나이저'는 이미 GUIDES 칩에 있어 겹치지 않게 넣지 않음.
#   카피클린은 운영사 성균관컨설팅의 문서검사(카피휴먼 사이트와 같은 주소).
CHIP_EXTRA = [("humanize/", "AI 휴머나이징"), ("humanizer/", "AI 글 인간화"), ("https://www.skkc.co.kr/ai-detector", "카피클린")]

CHIP_SKIP = {"ai-bypass"}   # 13.13 '우회' 칩은 첫 화면 · 도구 위에는 두지 않음(우회 도구로 읽히지 않게). 안내 모음 · 바닥글 · /ai-detector/ 에서 이어짐


def guide_hub(root):
    """13.12 /humanize/ 안내 모음: 검색어별 안내 페이지를 한 줄 설명과 함께(내부 링크 · AI 검색이 읽는 목차)"""
    return ('<section class="k-sec lp-hub" id="guides" aria-labelledby="gdT"><div class="k-wrap"><div class="k-head"><h2 class="k-h2" id="gdT">AI 작성률 · 휴머나이징 안내 모음</h2>'
            '<p class="k-lead">많이 찾는 질문마다 한 페이지로 정리했습니다. 페이지마다 맨 위에 같은 무료 검사 도구가 있습니다.</p></div><ul class="lp-hub-l">%s</ul></div></section>'
            % "".join('<li><a href="%s%s"><b>%s</b><span>%s</span></a></li>' % (root, g[0], guide_label(g), g[3]) for g in GUIDES))


def ico(name, cls="ico"):
    if name == "spark":
        return '<svg class="%s" viewBox="0 0 24 24" aria-hidden="true" style="stroke:none">%s</svg>' % (cls, SPARK)
    return '<svg class="%s" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % (cls, ICONS[name])


def brand(root):
    h = 30
    return ('<a class="k-logo" href="%s" aria-label="AIMarker(AI Marker · 에이아이마커) 홈"><img src="%sassets/brand/aimarker-logo.svg?v=%s" alt="AIMarker(AI Marker · 에이아이마커)" width="%d" height="%d"></a>'
            % (root or "./", root, VER, round(h * LOGO_W / LOGO_H), h))


def header(root, key):
    items = []
    for href, label in NAV:
        if href == "products":
            cur = " cur" if key in PRODUCT_PAGE_KEYS and key not in NAV_KEY["label/"] else ""
            groups = "".join('<div class="grp"><span>%s</span>%s</div>' % (g, "".join('<a href="%s%s"><i>%s</i><span><b>%s</b><small>%s</small></span></a>' % (root, h, ico(ic), t, d) for h, ic, t, d in links)) for g, links in MENU_GROUPS)
            items.append('<div class="k-dd%s"><button type="button" aria-haspopup="true" aria-expanded="false"><span>%s</span>%s</button>'
                         '<div class="k-menu">%s<div class="k-menu-f"><span>상담 없이 바로 시작합니다. AI 마킹은 사이트 1개 무료, 그다음은 토큰 코드 하나로</span><a href="%spricing/#credits">토큰 충전</a></div></div></div>'
                         % (cur, label, ico("chev"), groups, root))
        else:
            on = key in NAV_KEY.get(href, [])
            items.append('<a href="%s%s"%s><span>%s</span></a>' % (root, href, ' aria-current="page"' if on else "", label))
    # 12.0 주 단추는 보는 사람에 맞춤: 기업 페이지는 AI 마킹 무료 시작, 그 밖(첫 화면 · 개인 · 안내)은 AI 휴머나이징. 13.0 옆 글자 링크는 '토큰 충전'(도입 상담 대신)
    biz = key in PRODUCT_PAGE_KEYS
    if key == "humanize":
        cta = ('<a class="k-btn k-btn-p k-btn-s" href="%shumanize/#price">토큰 충전</a>' % root)
    elif key in LOCAL_KEYS:   # 13.9 기업 AI 검색 등록은 같은 페이지의 무료 진단 칸으로
        cta = '<a class="k-btn k-btn-p k-btn-s" href="#quick" data-lq>30초 진단</a>'
    elif key in ("geo", "geo-setup", "seo-setup", "geo-marketing"):   # 13.10 GEO 안내 페이지는 같은 페이지의 무료 진단 칸으로
        cta = '<a class="k-btn k-btn-p k-btn-s" href="#gForm" data-focus="gUrl">무료로 진단</a>'
    elif key == "commerce":   # 13.10 커머스는 같은 페이지의 피드 만들기 칸으로
        cta = '<a class="k-btn k-btn-p k-btn-s" href="#top" data-focus="cUrl">무료로 만들기</a>'
    elif key == "check":   # 13.10 광고 문구 검수는 같은 페이지의 글 칸으로
        cta = '<a class="k-btn k-btn-p k-btn-s" href="#top" data-focus="ctext">무료로 검수</a>'
    elif key == "home" or key in GUIDE_KEYS:   # 12.1 첫 화면은 바로 위 검사 칸으로(13.12 검색어 안내 페이지도 같은 페이지 맨 위 검사 칸으로)
        cta = '<a class="k-btn k-btn-p k-btn-s" href="#top" data-focus="hzText">무료로 검사</a>'
    elif biz:
        cta = ('<a class="k-btn k-btn-p k-btn-s" href="%ssite/">무료로 시작</a>' % root)
    else:
        cta = ('<a class="k-btn k-btn-p k-btn-s" href="%shumanize/">무료로 시작</a>' % root)
    # 13.0 주 단추 옆 글자 링크: 도입 상담 대신 '토큰 충전'(글 검사 화면은 주 단추가 이미 충전이라 뺌)
    side = '' if key == "humanize" else '<a class="k-hl opt cr13-hl" href="%spricing/#credits">토큰 충전</a>' % root
    b2c_sheet = '<span class="grp">AI 글 검사와 휴머나이징</span>' + "".join('<a href="%s%s">%s<small>%s</small></a>' % (root, h, t, d) for h, t, d in B2C_MENU)
    biz_sheet = "".join('<span class="grp">%s</span>' % g + "".join('<a href="%s%s">%s<small>%s</small></a>' % (root, h, t, d) for h, ic, t, d in links) for g, links in MENU_GROUPS[:2])
    # 13.10 휴대폰 메뉴는 보는 페이지에 맞는 묶음을 먼저(기업 · 브랜드 페이지는 마킹과 검색이 위로)
    sheet = (biz_sheet + b2c_sheet) if (biz or key in LOCAL_KEYS) else (b2c_sheet + biz_sheet)
    sheet += '<span class="grp">더 보기</span><a href="%sbusiness/">기업용 한눈에</a><a href="%spricing/">요금과 결제</a><a href="%sdevelopers/">개발자</a><a href="%stechnology/">기술</a><a href="%scompany/">회사</a>' % (root, root, root, root, root)
    sheet += '<button type="button" class="k-install" data-install hidden>%s<span><b>AIMarker 앱 설치</b><small>홈 화면에서 바로 열기</small></span></button>' % ico("phone")   # 13.10 설치형 웹 앱(k.js 가 설치할 수 있을 때만 보임)
    # 13.10 휴대폰 메뉴 아래 주 단추도 머리 주 단추와 같은 곳으로(브랜드 페이지는 30초 진단, GEO 는 무료 진단, 글 검사 화면은 검사 칸)
    sheet_p = '<a class="p" href="#top" data-focus="hzText">무료로 검사</a>' if key == "humanize" else cta.replace('class="k-btn k-btn-p k-btn-s"', 'class="p"')
    sheet += '<div class="ds-sheet-cta"><a href="%spricing/#credits">토큰 충전</a>%s</div>' % (root, sheet_p)
    return ('<a class="k-skip" href="#main">본문으로 건너뛰기</a>'
            '<header class="k-hd" id="hd"><div class="k-hd-in">%s<nav class="k-nav" aria-label="주 메뉴">%s</nav>'
            '<div class="k-hd-r">%s%s'
            '<button class="k-menu-btn" type="button" id="menuBtn" aria-label="메뉴 열기" aria-expanded="false" aria-controls="mnav">%s</button></div></div></header>'
            '<nav class="k-sheet" id="mnav" aria-label="모바일 메뉴">%s</nav>'
            % (brand(root), "".join(items), side, cta, ico("menu"), sheet))


def tabbar(root, key):
    out = []
    for h, ic, label, keys in TABS:
        out.append('<a href="%s%s"%s>%s<span>%s</span></a>' % (root or "./" if not h else root, h, ' aria-current="page"' if key in keys else "", ico(ic), label))
    out.append('<button type="button" data-open-menu aria-controls="mnav">%s<span>메뉴</span></button>' % ico("grid"))
    return '<nav class="k-tab" aria-label="빠른 이동">%s</nav>' % "".join(out)


def footer(root):
    b = BIZ
    biz = ['<span>운영 %s</span>' % b["name"], '<span>대표 %s</span>' % b["ceo"]]
    if b["no"]:
        biz.append('<span>사업자등록번호 %s</span>' % b["no"])
    if b["ecom"]:
        biz.append('<span>통신판매업 신고 %s</span>' % b["ecom"])
    if b["addr"]:
        biz.append('<span>%s</span>' % b["addr"])
    biz.append('<span>문의 <a href="mailto:%s">%s</a></span>' % (b["mail"], b["mail"]))
    biz.append('<span>결제 · 세금계산서는 운영사 성균관컨설팅이 처리합니다</span>')
    cols = [("제품", [("humanize/", "AI 휴머나이징"), ("label/", "AI 마킹"), ("site/", "설치 마법사"), ("mark/", "파일 AI 마킹"), ("local/", "기업 AI 검색 등록"), ("geo/", "AI 검색 노출 최적화"), ("geo-setup/", "GEO 세팅 · SEO 설정"), ("commerce/", "AI 커머스 엔진"), ("compliance/", "AI 컴플라이언스"), ("m/", "마크 확인")]),
            ("고객별", [("personal/", "개인 · 학생"), ("ai-rate/", "AI 작성률 낮추기"), ("resume/", "자기소개서 AI 검사"), ("academic/", "레포트 · 논문 AI 검사"), ("proof/", "AI 활용 증빙서"), ("local/", "브랜드 · 병원 · 매장 대표님"), ("local/clinic/", "병원 · 치과 AI 검색 등록"), ("pricing/#label", "1인 · 소상공인"), ("business/", "기업 · 기관 · 학교"), ("label/#service", "AI 서비스 회사"), ("report/", "일괄 확인 리포트"), ("check/", "광고 문구 검수"), ("contact/", "문의하기")]),
            ("개발자", [("developers/", "API와 SDK"), ("developers/#mcp", "MCP 서버"), ("developers/openapi.json", "OpenAPI 명세"), ("m.js", "AI 마킹 스크립트(공개 코드)"), ("v/", "사이트 AI 마크 확인"), ("llms.txt", "llms.txt"), (".well-known/aimarker-keys.json", "마크 서명 공개키"), ("verify/", "원장 확인")]),
            ("회사", [("company/", "회사 소개"), ("technology/", "기술"), ("pricing/", "요금과 토큰"), ("trust/", "신뢰와 판단 기준"), ("guide/", "광고와 AI 표시 가이드"), ("brand/", "브랜드 자료"), ("terms/", "이용약관"), ("privacy/", "<b>개인정보처리방침</b>")])]
    colhtml = "".join('<div><b>%s</b>%s</div>' % (t, "".join('<a href="%s%s">%s</a>' % (root, h, x) for h, x in links)) for t, links in cols)
    std = ('<div class="k-ft-std"><span><b>표준</b>C2PA, IPTC, XMP, schema.org, llms.txt</span>'
           '<span><b>서명</b>Ed25519(JWS), <a href="%s.well-known/aimarker-keys.json">공개키</a></span>'
           '<span><b>원장</b>하루치를 OpenTimestamps에 고정, <a href="%sverify/">확인하기</a></span></div>' % (root, root))
    # 13.12 AI 글 검사 안내 페이지 줄(모든 페이지에서 검색어 안내로 이어지게)
    std += ('<div class="k-ft-std k-ft-gd"><span><b>AI 글 검사 안내</b>%s</span></div>'
            % ", ".join('<a href="%s%s">%s</a>' % (root, g[0], guide_label(g)) for g in GUIDES))
    return ('<footer class="k-ft"><div class="k-wrap"><div class="k-ft-top"><div class="k-ft-brand">%s'
            '<p>AIMarker(AI Marker · 에이아이마커)는 글의 AI 작성률 검사와 휴머나이징, AI가 만든 이미지 · 영상 · 글의 AI 마크, 회사와 브랜드가 AI 검색에 정확히 소개되도록 돕는 GEO까지 한곳에서 하는 AI 콘텐츠 신뢰 플랫폼입니다.</p>%s'
            '<button type="button" class="k-install ft" data-install hidden>%s<span><b>AIMarker 앱 설치</b><small>휴대폰 · PC 홈 화면에</small></span></button>'
            '<div id="aimarker" class="ft-label"></div></div>'
            '<div class="k-ft-cols">%s</div></div>%s'
            '<div class="k-ft-biz">%s<br>'
            '<span><svg class="ico" viewBox="0 0 24 24" aria-hidden="true" style="display:inline-block;width:13px;height:13px;vertical-align:-2px;margin-right:5px">%s</svg><b>넣은 글과 파일은 저장하지 않습니다.</b> 글은 검사하거나 다듬을 때만 HTTPS로 보내고, 처리한 뒤 바로 버립니다. 한글 · 워드 · PDF 파일과 이미지는 이 브라우저 안에서만 읽고 서버로 보내지 않습니다.</span><br>'   # 12.05 12:59 대표: 법률 자문 · 적법성 문장은 바닥글에서 빼고 보안을 강조(약관 제4조 · 검수 화면의 '후보와 근거'는 그대로)
            '<span>AI 작성률은 정해진 기준에 따른 추정이며 증명이 아닙니다. AI 표시 문구는 <a href="https://kaiec.kr/" target="_blank" rel="noopener">한국AI윤리위원회</a> 기준을 따릅니다.</span><br>'
            '<span>© 2026 AIMarker(에이아이마커)</span></div></div></footer>'
            % (brand(root), kaiec_badge(root=root), ico("phone"), colhtml, std, "".join(biz), ICONS["lock"]))


def local_service_ld(ind, url):
    """13.9 기업 AI 검색 등록 서비스 구조화 데이터(대표 페이지와 업종 페이지 17개). 값은 CATALOG['local'] 그대로(부가세 별도)"""
    names = {}
    try:
        with open(os.path.join(HERE, "tools", "lp_local.json"), encoding="utf-8") as f:
            names = {d["k"]: d["n"] for d in json.load(f)}
    except Exception:
        pass
    who = names.get(ind, "")
    offers = []
    for t in CATALOG["local"]["tiers"]:
        if not t.get("m"):
            continue
        offers.append({"@type": "Offer", "name": t.get("full") or t["name"], "description": " · ".join(t["feat"][:4]),
                       "price": t["m"], "priceCurrency": "KRW", "url": SITE + "local/#packages", "seller": {"@id": SITE + "#org"},
                       "priceSpecification": {"@type": "UnitPriceSpecification", "price": t["m"], "priceCurrency": "KRW", "valueAddedTaxIncluded": False, "unitText": t.get("per", "1회")}})
    return {"@type": "Service", "@id": SITE + "local/#service", "name": "기업 AI 검색 등록", "alternateName": ["가게 AI 검색 등록", "자영업자 GEO 세팅", "가게 AI 검색 노출", "로컬 GEO"],
            "serviceType": "AI 검색 등록(GEO) · 브랜드 구조화 데이터", "url": SITE + "local/",
            "description": "손님이 ChatGPT · 제미나이 · 네이버 AI 브리핑 · 구글 AI 개요에 브랜드를 물을 때 AI가 정확한 정보를 읽도록, AI가 읽는 브랜드 페이지와 업종별 구조화 데이터를 만들어 구글 · 네이버 · 빙에 등록하고 지도 정보와 맞춥니다. 무료 진단, 홈페이지가 없어도 됩니다.",
            "provider": {"@id": SITE + "#org"}, "areaServed": {"@type": "Country", "name": "대한민국"},
            "audience": {"@type": "BusinessAudience", "audienceType": (who + " 운영자") if who else "자영업자 · 소상공인(병원 · 치과 · 한의원 · 네일샵 · 미용실 · 카페 · 음식점 · 학원 · 부동산 등)"},
            "offers": offers}


# 13.12(10.28) 구글 판매자 목록 · 제품 스니펫(Search Console '판매자 목록 구조화된 데이터 문제' 메일 대응).
#   반품(환불) 정책은 회사 단위로 한 번 적고 상품마다 @id 로 가리킴(구글 권장). 배송은 디지털 상품이라 이메일로 코드(배송비 0원).
RETURN_POLICY_ID = SITE + "#return-policy"
TOKEN_PRODUCT_ID = SITE + "humanize/#tokens"


def return_policy_ld():
    """이용약관 제7조의4(환불 및 정산 기준, 2026.12.02 대표 개정): 7일 안에는 남은 유료 토큰을 정상 단가(토큰당 99원)로 쓴 금액을 뺀 만큼,
    7일이 지나면 그 금액의 50%. 쓰지 않은 토큰을 7일 안에 돌려받는 경우를 구글 형식에 7일로 적음.
    (예전 2026.11.22: 쓴 토큰은 환불 없음, 남은 유료 토큰은 1년 안 요청분만 10% 빼고, 7일 안 청약철회는 빼지 않음)
    디지털 상품이라 돌려보낼 물건이 없으므로 returnMethod(우편 · 매장 반품)는 적지 않음"""
    return {"@type": "MerchantReturnPolicy", "@id": RETURN_POLICY_ID, "name": "토큰 · 디지털 상품 환불 기준(이용약관 제7조의4 환불 및 정산 기준)",
            "applicableCountry": "KR", "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 7,
            "returnFees": "https://schema.org/FreeReturn", "refundType": "https://schema.org/FullRefund", "merchantReturnLink": SITE + "terms/#norefund"}


def org_ld():
    return {"@type": "Organization", "@id": SITE + "#org", "name": "AIMarker", "alternateName": BRAND_ALT, "url": SITE,
            "logo": SITE + "assets/icon-512.png", "email": BIZ["mail"],
            "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": BIZ["mail"], "availableLanguage": "ko"},
            "parentOrganization": {"@type": "Organization", "name": BIZ["name"], "url": "https://www.skkc.co.kr/"},
            "hasMerchantReturnPolicy": return_policy_ld()}


def ship_ld():
    """디지털 상품: 결제하면 바로 이메일로 토큰 코드(13.13 서버 자동 발송, 배송비 0원, 대한민국). 처리 시간은 넉넉히 0~1일로 둠"""
    return {"@type": "OfferShippingDetails", "shippingRate": {"@type": "MonetaryAmount", "value": 0, "currency": "KRW"},
            "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "KR"},
            "deliveryTime": {"@type": "ShippingDeliveryTime",
                             "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"},
                             "transitTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 0, "unitCode": "DAY"}}}


def token_product_ld():
    """13.12 개인 토큰(AI 작성률 검사 · AI 휴머나이징)을 구글 판매자 목록 · 제품 스니펫 형식으로: 묶음(ProductGroup) 하나 + 충전 칸 4개(변형, 크기 = 토큰 수).
    칸마다 주소 /humanize/?pack=pr 이 그 칸을 고른 충전 창을 바로 엶(humanize.js, 예전 ?pack=t40 · c30 은 새 칸으로). 값은 CREDITS(부가세 포함) = 아임웹 96~99 판매가.
    그림은 assets/product/tokens-*.jpg(1:1 · 4:3 · 16:9, 토큰만 표기). 후기 · 별점은 실제로 받은 것이 생기기 전에는 넣지 않음
    2026.11.23 묶음(ProductGroup) 그림은 옛 칸(스탠다드 110 · 프로 500 · 프리미엄 1,200)이 그려진 tokens-* 대신 지금 BEST 칸 tokens-pr-* 로(옛 그림 파일은 그대로 둠)"""
    img = lambda k: [SITE + "assets/product/%s-%s.jpg" % (k, r) for r in ("1x1", "4x3", "16x9")]
    desc = ("AI 작성률 검사와 AI 휴머나이징(AI 글 인간화)에 쓰는 AIMarker 토큰입니다. 글이나 한글 · 워드 · PDF 파일을 넣으면 AI 작성률과 AI 패턴이 남은 문장을 보여 드리고, "
            "뜻은 그대로 둔 채 사람 문장으로 다듬습니다. 검사는 무료, 휴머나이징 1,000자 6토큰. 월 구독 없이 한 번 충전하고, 많이 충전할수록 토큰당 가격이 낮아집니다(라이트 100토큰 9,900원부터, 맥스 2,000토큰 69,900원). "
            "결제하면 바로 16자리 토큰 코드를 이메일로 보내 드리고, 남은 토큰은 사라지지 않고 이어서 씁니다.")
    variants = []
    for c in CREDITS:
        more = c["cr"] - c["base"]
        crs = format(c["cr"], ",")
        variants.append({"@type": "Product", "@id": TOKEN_PRODUCT_ID + "-" + c["id"], "sku": "AIM-TK-%d" % c["cr"], "inProductGroupWithID": "AIM-TK",
                         "name": "AIMarker 휴머나이징 토큰 %s %s토큰" % (c["name"], crs), "size": crs + "토큰", "image": img("tokens-" + c["id"]),
                         "description": "%s토큰%s. %s" % (crs, ("(%s토큰 + %s토큰 더)" % (format(c["base"], ","), format(more, ","))) if more else "", desc),
                         "brand": {"@type": "Brand", "name": "AIMarker"},
                         "offers": {"@type": "Offer", "url": SITE + "humanize/?pack=" + c["id"], "price": c["price"], "priceCurrency": "KRW",
                                    "priceSpecification": {"@type": "UnitPriceSpecification", "price": c["price"], "priceCurrency": "KRW", "valueAddedTaxIncluded": True},
                                    "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                                    "seller": {"@id": SITE + "#org"}, "shippingDetails": ship_ld(), "hasMerchantReturnPolicy": {"@id": RETURN_POLICY_ID}}})
    return {"@type": "ProductGroup", "@id": TOKEN_PRODUCT_ID, "name": "AIMarker 휴머나이징 토큰(AI 작성률 검사 · AI 글 인간화)", "productGroupID": "AIM-TK",
            "url": SITE + "humanize/", "description": desc, "image": img("tokens-pr"), "brand": {"@type": "Brand", "name": "AIMarker"},
            "variesBy": ["https://schema.org/size"], "hasVariant": variants}


def pricing_ld():
    """13.12 /pricing/ 은 여러 상품을 한 페이지에 나열하므로 Product(판매자 목록 대상)가 아니라 OfferCatalog 로(구글: 제품 리치 결과는 한 상품을 다루는 페이지만).
    개인 토큰은 /humanize/ 의 상품 변형을 가리키고, 기업 상품은 Service 로. 값은 CATALOG · CREDITS · BUNDLES 그대로"""
    anchor = {"label": "label", "service": "service", "geo": "geo", "geocare": "geo", "local": "local", "credit": "credit", "addon": "addons"}
    cats = [{"@type": "OfferCatalog", "name": "개인 토큰(AI 작성률 검사 · AI 휴머나이징, 부가세 포함)", "itemListElement": [
        {"@type": "Offer", "name": "%s %s토큰" % (c["name"], format(c["cr"], ",")), "price": c["price"], "priceCurrency": "KRW", "url": SITE + "humanize/?pack=" + c["id"],
         "itemOffered": {"@id": TOKEN_PRODUCT_ID + "-" + c["id"]}} for c in CREDITS]}]
    for key in ("label", "service", "geo", "geocare", "local", "credit", "addon"):
        c, offers = CATALOG[key], []
        for t in c["tiers"]:
            if not t.get("m"):
                continue
            nm = t.get("full") or ("%s %s" % (c["name"], t["name"]))
            offers.append({"@type": "Offer", "name": nm, "price": t["m"], "priceCurrency": "KRW", "url": SITE + "pricing/#" + anchor[key],
                           "priceSpecification": {"@type": "UnitPriceSpecification", "price": t["m"], "priceCurrency": "KRW", "valueAddedTaxIncluded": False, "unitText": t.get("per") or "1회"},
                           "itemOffered": {"@type": "Service", "name": nm, "provider": {"@id": SITE + "#org"}}})
        if offers:
            cats.append({"@type": "OfferCatalog", "name": "%s(%s)" % (c["name"], c["vat"]), "itemListElement": offers})
    for b in BUNDLES:
        cats.append({"@type": "OfferCatalog", "name": "묶음(부가세 별도)", "itemListElement": [{"@type": "Offer", "name": b["name"], "price": b["m"], "priceCurrency": "KRW", "url": SITE + "pricing/#geo",
                     "priceSpecification": {"@type": "UnitPriceSpecification", "price": b["m"], "priceCurrency": "KRW", "valueAddedTaxIncluded": False, "unitText": "1회"},
                     "itemOffered": {"@type": "Service", "name": b["name"], "description": " · ".join(b["feat"]), "provider": {"@id": SITE + "#org"}}}]})
    return {"@type": "OfferCatalog", "@id": SITE + "pricing/#catalog", "name": "AIMarker 요금과 토큰", "url": SITE + "pricing/", "itemListElement": cats}


def crumb_ld(meta, url):
    """13.12 빵 부스러기(검색 결과의 경로 표시): 머리 주석 crumb(이 페이지 이름) · crumb_parent('주소|이름', 없으면 생략)"""
    items = [("AIMarker", SITE)]
    if meta.get("crumb_parent"):
        h, n = meta["crumb_parent"].split("|", 1)
        items.append((n.strip(), SITE + h.strip()))
    items.append((meta["crumb"], url))
    return {"@type": "BreadcrumbList", "@id": url + "#crumb", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def auto_ld(meta, body, path, title, desc):
    """8.0: 모든 쪽에 구조화 데이터(운영 조직 · 이 페이지 · 자주 묻는 질문)를 자동으로. 우리 사이트도 GEO 기준을 지키게.
    13.12: 조직에 환불 기준, 페이지에 고친 날짜 · 빵 부스러기, product: tokens 페이지(/humanize/)에 상품, catalog: 1 페이지(/pricing/)에 요금 목록"""
    import html as _h
    if meta.get("layout") == "app" or meta.get("noindex"):
        return ""
    url = SITE + path
    own = meta.get("jsonld", "")
    graph = []
    if not own:
        graph.append(org_ld())
        wp = {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc, "inLanguage": "ko-KR",
              "isPartOf": {"@type": "WebSite", "@id": SITE + "#site", "url": SITE, "name": "AIMarker", "alternateName": SITE_ALT}, "publisher": {"@id": SITE + "#org"}}
        if meta.get("updated"):
            wp["dateModified"] = meta["updated"]
        if meta.get("published"):
            wp["datePublished"] = meta["published"]
        if meta.get("crumb"):
            wp["breadcrumb"] = {"@id": url + "#crumb"}
        graph.append(wp)
        if meta.get("crumb"):
            graph.append(crumb_ld(meta, url))
        if meta.get("product") == "tokens":
            graph.append(token_product_ld())
            wp["mainEntity"] = {"@id": TOKEN_PRODUCT_ID}
        if meta.get("catalog"):
            graph.append(pricing_ld())
            wp["mainEntity"] = {"@id": SITE + "pricing/#catalog"}
    tx = lambda s: re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", "", s))).strip()
    qa = []
    for m in re.finditer(r"<details[^>]*>\s*<summary[^>]*>((?:(?!</summary>|<details).)*?)</summary>\s*<p>((?:(?!</details>|<details).)*?)</p>\s*</details>", body, re.S):
        q, a = tx(m.group(1)), tx(m.group(2))
        if q and a:
            qa.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    if len(qa) >= 2 and "FAQPage" not in own:
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": qa[:20]})
    if meta.get("key") in LOCAL_KEYS and not own:   # 13.9 기업 AI 검색 등록: 우리 서비스도 AI가 읽게(서비스 · 요금 · 대상 업종)
        graph.append(local_service_ld(meta.get("lc_ind", ""), url))
        graph[1]["about"] = {"@id": SITE + "local/#service"}
    if not graph:
        return ""
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def page(meta, body):
    path = meta.get("path", "")
    depth = len([p for p in path.split("/") if p])
    root = "/" if meta.get("absroot") else "../" * depth
    for _ in range(3):   # 13.4 조각 안의 조각(hz-hero.inc → hz-tool.inc · hz-stage.inc)까지, 세 단계까지만
        if "{{inc:" not in body: break
        body = re.sub(r"\{\{inc:([\w.\-]+)\}\}", lambda m: open(os.path.join(HERE, "pages", m.group(1)), encoding="utf-8").read(), body)
    # 13.12 첫 화면 · /humanize/ 머리(hz-hero.inc)의 눈썹 줄과 h1 을 페이지마다(머리 주석 hero_k · hero_h1, 없으면 첫 화면 문구)
    body = body.replace("{{hero_k}}", meta.get("hero_k") or "AI 작성률 검사 · AI 작성률 낮추기 · AI 휴머나이징(AI 글 인간화)")
    body = body.replace("{{hero_h1}}", meta.get("hero_h1") or 'AI로 작성된 글은<br>검사기에 <span class="hz13-mk">필터링</span>됩니다')
    body = body.replace("{{guide_chips}}", guide_chips("{{root}}")).replace("{{guide_hub}}", guide_hub("{{root}}"))   # 13.12 검색어 안내 칩 · 안내 모음
    body = body.replace("{{root}}", root).replace("{{ver}}", VER).replace("{{logo_dk}}", logo_img(root, True)).replace("{{logo}}", logo_img(root)).replace("{{kaiec}}", kaiec_badge(root=root)).replace("{{kaiec_lg}}", kaiec_badge(lg=True, root=root)).replace("{{kaiec_dk}}", kaiec_badge(dark=True, root=root))
    body = body.replace("{{lc_ind}}", meta.get("lc_ind", ""))   # 13.9 브랜드 진단 도구의 업종(업종 페이지)
    body = re.sub(r"\{\{tiers:([a-z]+)(?::([a-z]+))?\}\}", lambda m: tiers_html(m.group(1), root, m.group(2)), body)
    body = re.sub(r"\{\{(?:passes|credits):(buy|link)\}\}", lambda m: credits_html(m.group(1), root), body)
    body = body.replace("{{credit_cost}}", credit_cost_html().replace("{{root}}", root))
    body = body.replace("{{credit_packs}}", credit_packs_html(root)).replace("{{credit_rates}}", credit_rates_html(root))
    # 11.0: 확인 도구 세 쪽(/v/ · /m/ · /verify/)을 잇는 같은 탭 줄
    body = re.sub(r"\{\{checknav:([a-z]+)\}\}", lambda m: '<nav class="ds-segnav" aria-label="확인 도구">' + "".join(
        '<a href="%s%s"%s>%s</a>' % (root, h, ' aria-current="page"' if k == m.group(1) else '', t)
        for k, h, t in (("v", "v/", "사이트 AI 마크 확인"), ("m", "m/", "마크 번호, 파일 확인"), ("verify", "verify/", "원장 확인"))) + '</nav>', body)
    body = re.sub(r"\{\{ico:([a-z0-9]+)\}\}", lambda m: ico(m.group(1)), body)
    title = meta["title"]
    desc = meta.get("desc", "")
    scripts = "".join('<script src="%s%s?v=%s" defer></script>' % (root, s.strip(), VER) for s in meta.get("scripts", "").split(",") if s.strip())
    # 우리 사이트에도 우리 표시를 붙임(직접 쓰는 모습). 생성기 화면은 미리보기만
    sl = meta.get("selflabel", "")
    if sl == "preview":
        scripts = '<script src="%sm.js?v=%s" data-preview defer></script>' % (root, VER) + scripts
    elif sl != "none":
        # 9.0: 휴대폰 아래 탭과 겹치지 않게 바닥글 안에 둠(밝은 바닥글).
        # 13.0: 넓은 화면(900px 이상)에서는 우리 사이트에도 고객 사이트와 같은 'AI 마킹' 단추가 왼쪽 아래에 떠 있음(은은한 움직임)
        look = 'data-style="inline" data-theme="light"' if meta.get("layout") != "app" else 'data-side="right"'
        scripts += ('<script src="%sm.js?v=%s" data-name="AIMarker" data-use="text image" data-level="assist" data-review="all" '
                    'data-privacy="1" data-auto="0" %s data-date="2026-10" defer></script>' % (root, VER, look))
        if meta.get("layout") != "app" and meta.get("key", "") not in NOTICE_INLINE_KEYS:   # 바로 앞 m.js(지연 실행)가 읽기 전에, 본문 옆 여백이 버튼보다 넓은 화면(1480px 이상)이면 떠 있는 버튼으로(도구 화면 · 좁은 화면은 바닥글 그대로)
            scripts += ('<script>(function(s){try{if(s&&window.matchMedia&&matchMedia("(min-width:1480px)").matches){s.setAttribute("data-style","badge");s.setAttribute("data-side","left")}}catch(e){}})(document.currentScript&&document.currentScript.previousElementSibling)</script>')
    pre = "".join('<script src="%s"></script>' % s.strip() for s in meta.get("prescripts", "").split(",") if s.strip())
    # 13.10 CSS 두 묶음(앞: am.css + 예전 CSS + 페이지 CSS, 뒤: 글꼴 + v9 · v10 · v11 · v13). 순서는 예전과 같음
    css_a = ([] if (meta.get("layout") == "app" or meta.get("v9")) else ["assets/site4.css", "assets/v8.css"]) + [x.strip() for x in meta.get("styles", "").split(",") if x.strip()]
    css_links = "".join('<link rel="stylesheet" href="%s%s?v=%s">' % (root, b, VER) for b in [css_bundle(CSS_BASE, "base")] + ([css_bundle(css_a)] if css_a else []) + [css_bundle(CSS_CORE, "core")])
    if meta.get("manifest"):
        pre += ('<link rel="manifest" href="%sapp/manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
                '<meta name="apple-mobile-web-app-title" content="AIMarker"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">' % root)
    jsonld = meta.get("jsonld", "") + auto_ld(meta, body, path, title, desc)
    # 13.12 색인하는 페이지는 큰 그림 미리보기 · 글 미리보기 길이 제한 없음(구글 · 빙, AI 개요에 인용될 때도)
    noindex = '<meta name="robots" content="noindex">' if meta.get("noindex") else '<meta name="robots" content="max-image-preview:large, max-snippet:-1">'
    # 13.8 검색 엔진 소유 확인(첫 화면에만): 네이버 서치어드바이저 메타 태그(파일 naverf99735e2bba0209dec440a039d0d83ca.html 도 루트에 있음) · 구글은 파일 google67694027f26c117c.html
    if meta.get("key") == "home":
        noindex += '<meta name="naver-site-verification" content="66dc0527816398b550007fe72a67ac3199b59b9f"><meta name="google-site-verification" content="oJ2S4yA-g2sgLY040U_gbYuTBgjj1ve83drH1xHW5QE">'
    # 13.11 플레이 스토어 앱(TWA)으로 열면 html.is-twa(앱은 /?src=twa 로 시작, 첫 화면 referrer 는 android-app://kr.aimarker.app). 탭이 살아 있는 동안 sessionStorage 로 이어 감
    twa = ("<script>(function(){try{var s=sessionStorage;if(/[?&]src=twa(&|$)/.test(location.search)||/^android-app:\\/\\/kr\\.aimarker\\.app/.test(document.referrer))s.setItem('am_twa','1');"
           "if(s.getItem('am_twa')==='1')document.documentElement.className+=' is-twa'}catch(e){}})()</script>")
    head = ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">' + twa +
            '<title>%s</title><meta name="description" content="%s">%s<link rel="canonical" href="%s%s">'
            '<meta property="og:type" content="website"><meta property="og:site_name" content="AIMarker(에이아이마커)"><meta property="og:title" content="%s">'
            '<meta property="og:description" content="%s"><meta property="og:url" content="%s%s"><meta property="og:image" content="%sassets/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta property="og:locale" content="ko_KR"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="%sassets/og.jpg"><meta name="theme-color" content="#FFFFFF">'
            # 13.15 구글 검색 결과 아이콘(지구본 → 지문): 구글은 SVG 아이콘을 쓰지 않음(PNG · ICO 등). 그래서 PNG(192, 투명 바탕) · ICO 를 앞에 두고 SVG 는 뺌
            '<link rel="icon" href="%sassets/favicon-192.png" type="image/png" sizes="192x192"><link rel="icon" href="%sfavicon.ico" sizes="16x16 32x32 48x48">'
            '<link rel="apple-touch-icon" href="%sassets/apple-touch-icon.png">'
            '%s%s%s</head>'
            % (title, desc, noindex, SITE, path, meta.get("ogtitle", title), desc, SITE, path, SITE, SITE, root, root, root,
               css_links, jsonld, pre))
    if meta.get("layout") != "app" and not meta.get("manifest"):   # 9.0: 휴대폰 홈 화면에 추가(웹 앱)
        head = head.replace('</head>', '<link rel="manifest" href="%smanifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
                            '<meta name="apple-mobile-web-app-title" content="AIMarker"><meta name="apple-mobile-web-app-status-bar-style" content="default"></head>' % root)
    if meta.get("layout") == "app":   # 작업 공간 · 승인 화면: 머리글 · 바닥글 없이
        return (head + '<body class="app" data-page="%s" data-root="%s">' % (meta.get("key", ""), root) + body +
                '<script src="%sassets/am.js?v=%s" defer></script>' % (root, VER) + scripts + '</body></html>\n')
    html = (head + '<body class="has-tab%s" data-page="%s" data-root="%s">' % (" v9" if meta.get("v9") else "", meta.get("key", ""), root) + header(root, meta.get("key", "")) +
            '<main id="main">' + body + '</main>' + footer(root) + tabbar(root, meta.get("key", "")) +
            '<script src="%sassets/am.js?v=%s" defer></script><script src="%sassets/k.js?v=%s" defer></script>' % (root, VER, root, VER) +
            '<script src="%sassets/products.js?v=%s" defer></script><script src="%sassets/order.js?v=%s" defer></script>' % (root, VER, root, VER) + scripts + '</body></html>\n')
    return html


def parse(src):
    m = re.match(r"\s*<!--(.*?)-->", src, re.S)
    meta = {}
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        src = src[m.end():]
    if "jsonld_file" in meta:
        with open(os.path.join(HERE, "pages", meta["jsonld_file"]), encoding="utf-8") as f:
            data = json.load(f)
        for n in (data.get("@graph") or [data]):   # 13.12 파일로 적은 조직(첫 화면 home.jsonld)에도 같은 환불 기준
            if n.get("@type") == "Organization" and n.get("@id") == SITE + "#org":
                n.setdefault("hasMerchantReturnPolicy", return_policy_ld())
        meta["jsonld"] = '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + '</script>'
    return meta, src


# ---------- AI 연동 자료(4.0): MCP 서버 · SDK · 함수 호출 도구 정의 · llms.txt ----------
MCP_VER = "2.4.1"
_IND = {"type": "string", "enum": ["auto", "gen", "food", "hfood", "cos", "med", "fin"],
        "description": "업종 규칙 팩. auto(글로 자동 판별) · gen 일반 상품 · food 일반식품 · hfood 건강기능식품 · cos 화장품 · med 의료 · fin 금융. 모르면 auto."}
_FLAGS = {"type": "object", "description": "콘텐츠 정보(모르면 비움).", "properties": {
    "sponsored": {"type": "boolean", "description": "대가(제품 · 원고료 · 할인)를 받은 콘텐츠인지"},
    "aiPerson": {"type": "boolean", "description": "AI로 만든 인물 · 목소리 · 아바타가 나오는지"},
    "aiMedia": {"type": "boolean", "description": "AI로 만든 이미지 · 영상을 쓰는지"}}}
_GUIDE = {"type": "object", "description": "브랜드 정책(선택).", "properties": {
    "ban": {"type": "array", "items": {"type": "string"}, "description": "쓰지 않을 말"},
    "must": {"type": "array", "items": {"type": "string"}, "description": "꼭 넣을 문구"}}}
_LABEL = {"type": "string", "enum": ["auto", "ai_generated", "ai_edited", "ai_assisted", "no_ai"],
          "description": "auto(파일 근거로 정함, 근거가 없으면 발급하지 않음) · ai_generated(AI 생성) · ai_edited(AI 편집 · 합성) · ai_assisted(AI 보조) · no_ai(AI 미사용, 사용자가 그렇다고 말했을 때만). 근거와 맞지 않는 표시는 서버가 막습니다."}
_TOOLS = {"type": "array", "items": {"type": "string"}, "description": "사용한 AI 도구 이름(예: Midjourney · ChatGPT). AI 미사용이면 비움"}
# (이름, API 동작, 설명, 입력 속성, 필수) · path 는 실행 코드가 파일을 읽어 aim-extract 특징값(features · pack)으로 바꿔 보내고, content 는 SHA-256 으로 바꿔 h 로 보냄
FC_TOOLS = [
    ("aimarker_analyze_file", "am.analyze", "이미지 · 영상 · 오디오 · 문서 파일의 AI 사용 근거(C2PA 서명 재검증 · 생성 도구 기록 · 메타데이터)를 확인합니다. 판정(verdict.ai: used · not_used · unknown), 근거(basis: verified 서명 검증 · record 파일 기록 · none), 고를 수 있는 표시(allowed), 근거로 정해지는 표시(suggest), 같은 · 비슷한 파일의 기존 마크를 돌려줍니다. 파일은 실행 환경에서 읽고 원본은 보내지 않습니다.",
     {"path": {"type": "string", "description": "파일 경로"}}, ["path"]),
    ("aimarker_analyze_text", "am.analyze", "글의 해시와 AI 활용을 밝히는 표현 여부로 같은 글의 기존 마크와 주의할 점을 확인합니다. 글은 파일 기록이 없어 AI 사용 여부를 글만으로 판정하지 않습니다. 원문은 보내지 않습니다.",
     {"text": {"type": "string", "description": "확인할 글"}}, ["text"]),
    ("aimarker_mark", "am.mark", "파일(path) 또는 글(text)에 서명된 AIMarker 마크를 발급합니다. 마크 번호 · 확인 주소(aimarker.kr/m/) · 관리 키(한 번만) · 서명(JWS) · 원장 번호를 돌려줍니다. 근거와 맞지 않는 표시는 CONFLICT, 비슷한 이미지에 AI 마크가 있으면 CONFIRM(사용자가 확인한 뒤 confirm: true). 이 대화에서 AI가 만들거나 고친 콘텐츠는 AI 사용 표시를 고르고 tools 에 적으세요.",
     {"path": {"type": "string", "description": "파일 경로(path 와 text 가운데 하나)"}, "text": {"type": "string", "description": "글(원문은 보내지 않음)"}, "label": _LABEL, "tools": _TOOLS,
      "title": {"type": "string", "description": "콘텐츠 이름(선택)"}, "issuer": {"type": "string", "description": "발급자 이름(선택)"}, "confirm": {"type": "boolean", "description": "CONFIRM 질문을 사용자가 확인했을 때만 true"}}, ["label"]),
    ("aimarker_mark_info", "am.markinfo", "마크 번호(AM-로 시작)로 표시 · 근거 · 상태(유효 · 철회) · 공개 근거 · 이력과 서명(cred)을 확인합니다. 누구나 쓸 수 있습니다.",
     {"id": {"type": "string", "description": "마크 번호"}}, ["id"]),
    ("aimarker_find_marks", "am.lookup", "파일(path) 또는 SHA-256 · 지각 해시(dhash)로 이미 발급된 마크를 찾습니다(같은 파일 · 발급자가 등록한 표시본 · 비슷한 이미지).",
     {"path": {"type": "string"}, "sha256": {"type": "string", "description": "소문자 16진수 64자"}, "dhash": {"type": "string", "description": "16진수 16자"}}, []),
    ("aimarker_verify_mark", "am.pubkey", "마크 서명(JWS · EdDSA)을 AIMarker 공개키로 확인합니다. 실행 코드가 공개키(https://aimarker.kr/.well-known/aimarker-keys.json)로 직접 확인하고 서명 내용(마크 번호 · 표시 · 근거 · 원본 해시)을 돌려줍니다.",
     {"credential": {"type": "string", "description": "마크 서명(JWS) 문자열"}}, ["credential"]),
    ("aimarker_anchor", "am.anchor", "하루치 원장을 묶은 뿌리 해시와 OpenTimestamps 증명(공개 앵커)을 확인합니다. date(YYYY-MM-DD) 또는 원장 번호(id, LG로 시작).",
     {"date": {"type": "string"}, "id": {"type": "string"}}, []),
    ("aimarker_check", "am.check", "부가 기능: 광고 · 상세페이지 · SNS 문구를 한국 광고 규칙(표시광고법 · 식품 · 건강기능식품 · 화장품 · 의료 · 금융 광고 규제)과 협찬 · 가상인물 · AI 표시 기준으로 검수합니다. 위험 후보마다 근거 법령 · 이유 · 바꿀 말(reps)과 붙일 표시, 출고 결정(fix · expert · review · clear)을 돌려줍니다. 결과는 위험 후보이며 법률 자문이 아닙니다.",
     {"text": {"type": "string", "description": "검수할 문구(5,000자까지)"}, "ind": _IND, "flags": _FLAGS, "guide": _GUIDE}, ["text"]),
    ("aimarker_auto_fix", "am.auto", "부가 기능: 검수 · 고치기 · 다시 검수를 서버에서 끝까지 자동으로 합니다. outcome(pass 그대로 출고 가능 · fixed 자동 수정 후 출고 가능 · return 반려), 고친 문구(text), 바꾼 곳(applied), 남은 위험 후보(left)를 돌려줍니다.",
     {"text": {"type": "string"}, "ind": _IND, "flags": _FLAGS, "guide": _GUIDE, "stamp": {"type": "boolean", "description": "고친 문구의 해시를 원장에 남길지"}}, ["text"]),
    ("aimarker_label", "am.label", "붙일 표시 문구를 받습니다(한국AI윤리위원회 기준). kind: image · video · person(가상인물) · text · sponsor(광고 · 협찬). 짧은 표시 · 긴 문장 · HTML · 마크다운 · IPTC 값을 돌려줍니다.",
     {"kind": {"type": "string", "enum": ["image", "video", "person", "text", "sponsor"]}, "level": {"type": "string", "enum": ["gen", "edit"], "description": "gen: AI로 만듦 · edit: AI로 고침"}}, ["kind"]),
    ("aimarker_geo_check", "am.geo", "사이트 · 상품 쪽 주소 하나로 AI 검색 준비 점수(0~100: AI 크롤러 접근 · 구조화 데이터 · 본문 · 메타 · 질문과 답 · 이미지 · 신뢰)와 붙여 넣을 고칠 코드(JSON-LD · llms.txt · robots.txt · 메타 · FAQ)를 받습니다. 상품 쪽이면 AI 상품 피드 한 줄도 줍니다.",
     {"url": {"type": "string", "description": "사이트 · 상품 쪽 주소"}}, ["url"]),
    ("aimarker_detect_text", "am.detect", "글의 AI 작성률(0~100)과 판정(band: 안전 · 고위험 · 부적합, AIMarker 판정 기준 1.0) · 판정 근거(band.why) · 구간별 검출 · AI 문체 특성 · 종합 의견과 AI 패턴이 몰린 문장을 받습니다. 같은 글은 언제나 같은 값 · 같은 판정입니다. 추정일 뿐 증명이 아니므로 결과만으로 사람을 판단하지 마세요. 글은 서버로 보내지만 저장하지 않습니다. 6,000자까지. 체험 키는 맛보기(판정 · 수치는 같은 값, 문장 위치는 가장 뚜렷한 2개만)이고, 토큰 코드(pass)를 함께 보내면 모든 문장 · 구간을 받습니다.",
     {"text": {"type": "string", "description": "확인할 글(6,000자까지)"}, "pass": {"type": "string", "description": "토큰 코드(선택). 글자 수만큼 토큰이 빠짐: 1,000자 3토큰(최소 1.5토큰), 600자 이하는 0. 응답 숫자는 0.1토큰 단위. 코드가 없으면 맛보기"}}, ["text"]),
    ("aimarker_stamp", "am.stamp", "보고서 · 콘텐츠 버전 · 승인 기록을 증거 원장에 남깁니다. content 는 실행 코드에서 SHA-256 해시(h)로 바꿔 보내므로 내용은 서버로 가지 않습니다. 원장 번호와 서버 시각을 돌려주고, 하루치 원장은 다음 날 공개 앵커로 묶입니다.",
     {"content": {"type": "string", "description": "기록할 내용(실행 코드가 해시로 바꿈)"}, "k": {"type": "string", "enum": ["report", "version", "approval"], "description": "기록 종류"}, "n": {"type": "integer", "description": "보고서에 든 소재 수(선택)"}}, ["content"]),
    ("aimarker_verify", "am.verify", "원장 번호(id, LG로 시작)나 내용(content, 실행 코드가 해시로 바꿈)으로 증거 원장 기록을 확인합니다.",
     {"id": {"type": "string", "description": "원장 번호"}, "content": {"type": "string", "description": "확인할 내용"}}, []),
]


def _gemini_schema(x):
    """Gemini 함수 선언용: 지원하지 않을 수 있는 키(minLength · maxLength · pattern)를 뺌"""
    if isinstance(x, dict):
        return {k: _gemini_schema(v) for k, v in x.items() if k not in ("minLength", "maxLength", "pattern")}
    if isinstance(x, list):
        return [_gemini_schema(v) for v in x]
    return x


def build_ai_assets():
    import shutil
    import tarfile
    import io
    os.makedirs(os.path.join(ROOT, "mcp"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "sdk"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "developers", "tools"), exist_ok=True)
    src_mcp = os.path.join(HERE, "mcp")
    # 2.0: 출처 판독기(aim-extract)를 MCP 파일 안에 넣어 파일 하나로 돌게 함
    with open(os.path.join(src_mcp, "aimarker-mcp.src.mjs"), encoding="utf-8") as f:
        mcp_src = f.read()
    with open(os.path.join(HERE, "lib", "aim-extract.js"), encoding="utf-8") as f:
        aim_src = f.read()
    with open(os.path.join(HERE, "lib", "aim-report.js"), encoding="utf-8") as f:
        rep_src = f.read()
    assert "/*@@AIM_EXTRACT@@*/" in mcp_src and "/*@@AIM_REPORT@@*/" in mcp_src and "VERSION = '%s'" % MCP_VER in mcp_src
    mcp_out = mcp_src.replace("/*@@AIM_EXTRACT@@*/", aim_src.rstrip("\n")).replace("/*@@AIM_REPORT@@*/", rep_src.rstrip("\n"))
    with open(os.path.join(ROOT, "mcp", "aimarker-mcp.mjs"), "w", encoding="utf-8") as f:
        f.write(mcp_out)
    # npx 용 꾸러미(npm pack 과 같은 모양: package/ 아래 파일, 시각 고정)
    tgz = os.path.join(ROOT, "mcp", "aimarker-mcp-%s.tgz" % MCP_VER)
    buf = io.BytesIO()
    import gzip
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for name in ("package.json", "aimarker-mcp.mjs", "README.md"):
                data = mcp_out.encode("utf-8") if name == "aimarker-mcp.mjs" else open(os.path.join(src_mcp, name), "rb").read()
                ti = tarfile.TarInfo("package/" + name)
                ti.size, ti.mtime, ti.mode = len(data), 499162500, 0o755 if name.endswith(".mjs") else 0o644
                tar.addfile(ti, io.BytesIO(data))
    old = open(tgz, "rb").read() if os.path.exists(tgz) else b""
    if old != buf.getvalue():
        open(tgz, "wb").write(buf.getvalue())
    # SDK 1.0: JavaScript 는 aim-extract 를 넣어 파일 하나로, Python 은 그대로
    with open(os.path.join(HERE, "sdk", "aimarker.src.mjs"), encoding="utf-8") as f:
        sdk_src = f.read()
    assert "/*@@AIM_EXTRACT@@*/" in sdk_src and "/*@@AIM_REPORT@@*/" in sdk_src
    with open(os.path.join(ROOT, "sdk", "aimarker.mjs"), "w", encoding="utf-8") as f:
        f.write(sdk_src.replace("/*@@AIM_EXTRACT@@*/", aim_src.rstrip("\n")).replace("/*@@AIM_REPORT@@*/", rep_src.rstrip("\n")))
    shutil.copyfile(os.path.join(HERE, "sdk", "aimarker.py"), os.path.join(ROOT, "sdk", "aimarker.py"))
    shutil.copyfile(os.path.join(HERE, "sdk", "aimarker-tools.mjs"), os.path.join(ROOT, "sdk", "aimarker-tools.mjs"))
    # 함수 호출 도구 정의 세 가지 모양
    def params(props, req):
        o = {"type": "object", "properties": props}
        if req:
            o["required"] = req
        return o
    openai = [{"type": "function", "name": n, "description": d, "parameters": params(pr, rq), "strict": False} for n, a, d, pr, rq in FC_TOOLS]
    anthropic = [{"name": n, "description": d, "input_schema": params(pr, rq)} for n, a, d, pr, rq in FC_TOOLS]
    gemini = {"functionDeclarations": [{"name": n, "description": d, "parameters": _gemini_schema(params(pr, rq))} for n, a, d, pr, rq in FC_TOOLS]}
    actions = {n: a for n, a, d, pr, rq in FC_TOOLS}
    for fname, data in (("openai.json", openai), ("anthropic.json", anthropic), ("gemini.json", gemini), ("actions.json", actions)):
        with open(os.path.join(ROOT, "developers", "tools", fname), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
    # AI가 읽는 문서
    for name in ("llms.txt", "llms-full.txt"):
        shutil.copyfile(os.path.join(HERE, "ai", name), os.path.join(ROOT, name))
    shutil.copyfile(os.path.join(HERE, "ai", "openapi.json"), os.path.join(ROOT, "developers", "openapi.json"))
    # 5.0 공개 판독기 · 마크 삽입 배지 · 마크 서명 공개키
    os.makedirs(os.path.join(ROOT, "lib"), exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "lib", "aim-extract.js"), os.path.join(ROOT, "lib", "aim-extract.js"))
    shutil.copyfile(os.path.join(HERE, "lib", "aim-report.js"), os.path.join(ROOT, "lib", "aim-report.js"))
    shutil.copyfile(os.path.join(HERE, "lib", "aim-seo.js"), os.path.join(ROOT, "lib", "aim-seo.js"))   # 6.0 검색 · AI 검색 꾸러미
    os.makedirs(os.path.join(ROOT, "m"), exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "m", "embed.js"), os.path.join(ROOT, "m", "embed.js"))
    # 10.0 자동 표시 3.0: 지문 심볼 경로를 넣어 m.js 한 파일로. 13.1 부터 로고와 같은 지문(전체 심볼, viewBox 0 0 84.97 100)
    sym = open(os.path.join(ROOT, "assets", "brand", "aimarker-symbol.svg"), encoding="utf-8").read()
    fp_d = re.search(r'<path fill="url\(#amg\)" d="([^"]+)"', sym).group(1)
    lab = open(os.path.join(HERE, "m", "label.src.js"), encoding="utf-8").read()
    assert "@@FP@@" in lab
    out = lab.replace("@@FP@@", fp_d)
    old_m = open(os.path.join(ROOT, "m.js"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "m.js")) else ""
    if old_m != out:
        open(os.path.join(ROOT, "m.js"), "w", encoding="utf-8").write(out)
    # 10.0 AI 마크 넣기(브라우저) 라이브러리
    st = open(os.path.join(HERE, "lib", "aimarker-stamp.src.js"), encoding="utf-8").read()
    assert "@@FP@@" in st
    st = st.replace("@@FP@@", fp_d)
    sp = os.path.join(ROOT, "lib", "aimarker-stamp.js")
    if not os.path.exists(sp) or open(sp, encoding="utf-8").read() != st:
        open(sp, "w", encoding="utf-8").write(st)
    # 등록 사이트 목록(정적, AIMarker 확인 페이지가 읽음)
    os.makedirs(os.path.join(ROOT, "r"), exist_ok=True)
    reg = json.load(open(os.path.join(HERE, "registry", "sites.json"), encoding="utf-8"))
    with open(os.path.join(ROOT, "r", "sites.json"), "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.makedirs(os.path.join(ROOT, ".well-known"), exist_ok=True)
    with open(os.path.join(ROOT, ".well-known", "aimarker-keys.json"), "w", encoding="utf-8") as f:
        json.dump({"issuer": "https://aimarker.kr", "about": "AIMarker 마크 서명 공개키(JWS · EdDSA/Ed25519). 마크의 kid 와 같은 키로 서명을 확인하세요. https://aimarker.kr/developers/#verify",
                   "keys": MARK_KEYS}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    # 13.11 안드로이드 앱(TWA) 연결: 이 사이트를 kr.aimarker.app 이 전체 화면으로 열어도 된다는 확인 파일
    with open(os.path.join(ROOT, ".well-known", "assetlinks.json"), "w", encoding="utf-8") as f:
        json.dump([{"relation": ["delegate_permission/common.handle_all_urls"],
                    "target": {"namespace": "android_app", "package_name": ANDROID_APP["package"], "sha256_cert_fingerprints": ANDROID_APP["sha256"]}}], f, indent=2)
        f.write("\n")


def build_stores():
    """13.9 기업 AI 검색 등록: _src/stores/*.json → p/<주소>/index.html(Node, _src/tools/store_render.js 가 화면과 같은 엔진으로) + p/index.html 목록.
    올린 브랜드가 없으면 아무것도 만들지 않음(빈 목록 페이지를 공개하지 않음). 결과 목록을 돌려줌(사이트맵 · llms.txt)"""
    sdir = os.path.join(HERE, "stores")
    files = [f for f in sorted(os.listdir(sdir)) if f.endswith(".json") and not f.startswith("_")] if os.path.isdir(sdir) else []
    if not files:
        return []
    import subprocess
    r = subprocess.run(["node", os.path.join(HERE, "tools", "store_render.js")], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("브랜드 페이지 만들기 실패: " + (r.stderr or r.stdout)[-800:])
    stores = json.loads(r.stdout or "[]")
    if not stores:
        return []
    import html as _h
    cards = "".join('<a href="%s/"><b>%s</b><span>%s · %s</span><small>%s</small><em>%s 확인</em></a>' % (
        _h.escape(x["slug"]), _h.escape(x["name"]), _h.escape(x["area"] or ""), _h.escape(x["noun"]), _h.escape(x["intro"][:90] + ("…" if len(x["intro"]) > 90 else "")), _h.escape(x["updated"].replace("-", "."))) for x in stores)
    body = ('<section class="k-phero" aria-labelledby="h1"><div class="k-wrap"><p class="k-crumb"><a href="{{root}}">AIMarker</a>{{ico:chev}}<a href="{{root}}local/">기업 AI 검색 등록</a>{{ico:chev}}<span>등록 브랜드</span></p>'
            '<h1 class="k-h1" id="h1">AI 검색에 등록한 브랜드</h1><p class="k-lead">브랜드가 직접 확인한 정보(이름 · 주소 · 시간 · 가격 · 편의)를 AI가 읽는 형식으로 정리한 페이지입니다. 정보는 브랜드가 확인한 날 기준입니다.</p></div></section>'
            '<section class="k-sec k-tight"><div class="k-wrap"><nav class="lc-inds lc-stores" aria-label="등록 브랜드">%s</nav>'
            '<p class="k-small" style="margin-top:18px">우리 브랜드도 올리려면 <a href="{{root}}local/">기업 AI 검색 등록</a>에서 무료로 진단해 보세요.</p></div></section>') % cards
    meta = {"path": "p/", "key": "local-dir", "v9": "1", "title": "AI 검색에 등록한 브랜드 | AIMarker 기업 AI 검색 등록", "desc": "AIMarker 기업 AI 검색 등록으로 올린 브랜드 목록입니다. 브랜드가 직접 확인한 이름 · 주소 · 영업시간 · 가격 · 편의 정보를 AI가 읽는 형식(구조화 데이터)으로 정리했습니다.", "styles": "assets/local.css", "selflabel": "footer"}
    os.makedirs(os.path.join(ROOT, "p"), exist_ok=True)
    with open(os.path.join(ROOT, "p", "index.html"), "w", encoding="utf-8") as f:
        f.write(page(meta, body))
    print("올린 브랜드:", ", ".join("%s(%s점)" % (x["slug"], x["score"]) for x in stores))
    return stores


RSS_LINK = '<link rel="alternate" type="application/rss+xml" title="AIMarker 안내 글" href="%srss.xml">' % SITE


def write_rss(feed):
    """13.33 rss.xml: 날짜(updated)가 적힌 안내 · 검색어 쪽을 최근 고친 순서로(최대 50개). 제목 · 설명은 쪽의 것 그대로"""
    import html as _h, datetime as _d
    def rfc(d):
        try:
            t = _d.datetime.strptime(d, "%Y-%m-%d")
        except ValueError:
            t = _d.datetime.strptime(TODAY, "%Y-%m-%d")
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][t.weekday()]
        mons = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][t.month - 1]
        return "%s, %02d %s %d 09:00:00 +0900" % (days, t.day, mons, t.year)
    items = sorted(feed, key=lambda x: (x[0], x[1]), reverse=True)[:50]
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>',
           '<title>AIMarker 안내 글</title><link>%s</link>' % SITE,
           '<description>AI 작성률 검사 · AI 작성률 낮추기 · AI 휴머나이징 안내 글(AIMarker)</description><language>ko</language>',
           '<atom:link href="%srss.xml" rel="self" type="application/rss+xml"/>' % SITE,
           '<lastBuildDate>%s</lastBuildDate>' % rfc(TODAY)]
    for d, path, title, desc in items:
        url = SITE + path
        out.append('<item><title>%s</title><link>%s</link><guid isPermaLink="true">%s</guid><pubDate>%s</pubDate><description>%s</description></item>' % (
            _h.escape(title), url, url, rfc(d), _h.escape(desc)))
    out.append('</channel></rss>')
    with open(os.path.join(ROOT, "rss.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def main():
    pages_dir = os.path.join(HERE, "pages")
    built = []
    feed = []   # 13.33 RSS 항목(날짜, 주소, 제목, 설명)
    # 13.10 지난 빌드의 CSS 묶음을 지우고 이번 페이지가 쓰는 것만 다시 만듦(쓰지 않는 묶음이 남지 않게)
    for old in os.listdir(os.path.join(ROOT, "assets")):
        if old.startswith("b-") and old.endswith(".css"):
            os.remove(os.path.join(ROOT, "assets", old))
    for name in sorted(os.listdir(pages_dir)):
        if not name.endswith(".html"):
            continue
        with open(os.path.join(pages_dir, name), encoding="utf-8") as f:
            meta, body = parse(f.read())
        out_rel = meta.get("out") or (meta.get("path", "") + "index.html")
        out = os.path.join(ROOT, out_rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(page(meta, body).replace('<link rel="canonical"', RSS_LINK + '<link rel="canonical"', 1))   # 13.33 RSS 알림 줄
        if meta.get("noindex"):
            continue
        built.append(out_rel)
        if meta.get("updated") and out_rel.endswith("index.html"):   # 13.33 RSS: 날짜가 적힌 안내 · 검색어 쪽
            feed.append((meta.get("updated"), out_rel[:-len("index.html")], meta.get("title", ""), meta.get("desc", "")))
    # 옮긴 주소: 예전 주소로 들어오면 새 주소로(쿼리 · # 그대로)
    for old, new in REDIRECTS:
        out = os.path.join(ROOT, old, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write('<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>AIMarker</title><meta name="robots" content="noindex">'
                    '<link rel="canonical" href="%s%s"><meta http-equiv="refresh" content="0; url=../%s">'
                    '<script>location.replace("../%s" + location.search + location.hash)</script></head>'
                    '<body><p><a href="../%s">AIMarker %s 페이지로 이동합니다</a></p></body></html>\n' % (SITE, new, new, new, new, new.strip("/")))
    stores = build_stores()   # 13.9 올린 브랜드 페이지(없으면 빈 목록)
    # 사이트맵
    urls = [b[:-len("index.html")] for b in built if b.endswith("index.html") and "404" not in b]
    if stores:
        urls += ["p/"] + ["p/%s/" % x["slug"] for x in stores]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in sorted(urls, key=lambda x: (x.count("/"), x)):
        sm.append("<url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (SITE, u, TODAY))
    sm.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")
    write_rss(feed)   # 13.33 네이버 · 구글 · 빙이 새 글을 빨리 알게
    # 작업 공간 서비스 워커 저장소 이름도 같은 판으로(옛 저장분 지우기)
    swp = os.path.join(ROOT, "app", "sw.js")
    if os.path.exists(swp):
        sw = open(swp, encoding="utf-8").read()
        sw2 = re.sub(r"var V = 'am-app-[^']*';", "var V = 'am-app-%s';" % VER, sw)
        if sw2 != sw:
            open(swp, "w", encoding="utf-8").write(sw2)
    # 13.10 앱(설치형 웹 앱): 서비스 워커(공유 받기 + 오프라인 화면 + 판 번호 붙은 파일 저장)와 오프라인 화면을 판마다 다시 씀
    with open(os.path.join(ROOT, "aimarker-sw.js"), "w", encoding="utf-8") as f:
        f.write(open(os.path.join(HERE, "app", "sw.src.js"), encoding="utf-8").read().replace("@@VER@@", VER))
    os.makedirs(os.path.join(ROOT, "offline"), exist_ok=True)
    with open(os.path.join(ROOT, "offline", "index.html"), "w", encoding="utf-8") as f:
        f.write(open(os.path.join(HERE, "app", "offline.html"), encoding="utf-8").read().replace("@@VER@@", VER))
    build_ai_assets()
    if stores:   # llms.txt 끝에 등록 브랜드(브랜드가 확인한 사실 한 줄씩)
        with open(os.path.join(ROOT, "llms.txt"), "a", encoding="utf-8") as f:
            f.write("\n## 등록 브랜드(기업 AI 검색 등록)\n\n" + "".join("- [%s](%s): %s (브랜드 확인 %s)\n" % (x["name"], x["url"], x["intro"], x["updated"]) for x in stores))
    # 13.9 IndexNow 키 파일(네이버 · 빙)
    with open(os.path.join(ROOT, INDEXNOW_KEY + ".txt"), "w", encoding="utf-8") as f:
        f.write(INDEXNOW_KEY)
    with open(os.path.join(ROOT, "assets", "products.js"), "w", encoding="utf-8") as f:
        f.write(products_js())
    print("만든 페이지:", ", ".join(built))


if __name__ == "__main__":
    sys.exit(main())
