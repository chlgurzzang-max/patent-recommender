import streamlit as st
import requests
import xml.etree.ElementTree as ET

st.set_page_config(page_title="특허 추천기", layout="wide")

st.title("🔍 내 비즈니스에 딱 맞는 특허 자동 추천")
st.write("자연어로 자세히 적어주세요. 핵심 키워드를 포함하면 더 잘 찾아드려요!")

api_key = st.text_input(
    "KIPRIS REST AccessKey", 
    type="password",
    placeholder="마이페이지에서 복사한 긴 키를 붙여넣으세요"
)

business = st.text_area(
    "📝 당신이 필요한 기술에 대해 키워드를 적어주세요",
    placeholder="예: 식품 셀룰로오스 프리믹스 쌀면(키워드 사이는 띄어쓰기만 권장)",
)

if st.button("🚀 특허 검색하기", type="primary"):
    if not api_key:
        st.error("❌ API Key를 입력해주세요!")
    elif not business.strip():
        st.error("❌ 비즈니스 내용을 입력해주세요!")
    else:
        with st.spinner("🔍 KIPRIS에서 특허를 검색하고 있습니다..."):
            url = "https://plus.kipris.or.kr/kipo-api/kipi/patUtiModInfoSearchSevice/getAdvancedSearch"
            
            params = {
                "ServiceKey": api_key,
                "word": business,
                "numOfRows": 100,
                "pageNo": 1,
                "sortSpec": "date",
                "descSort": "true"
            }
            
            try:
                response = requests.get(url, params=params, timeout=20)
                
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    items = root.findall(".//item")
                    
                    if items:
                        st.success(f"✅ 총 {len(items)}개의 관련 특허를 찾았습니다!")
                        for item in items:
                            title = item.findtext("inventionTitle") or "제목 없음"
                            app_no = item.findtext("applicationNumber") or "출원번호 없음"
                            applicant = item.findtext("applicantName") or "출원인 없음"
                            abstract = item.findtext("astrtCont") or "요약 없음"
                            app_date = item.findtext("applicationDate") or ""
                            
                            st.subheader(title)
                            st.caption(f"**출원번호**: {app_no} | **출원일**: {app_date} | **출원인**: {applicant}")
                            
                            # 요약 더 길게 표시
                            st.write(abstract[:800] + "..." if len(abstract) > 800 else abstract)
                            
                            # KIPRIS 검색 결과 페이지로 연결 (가장 안정적)
                            search_url = f"https://www.kipris.or.kr/khome/search/searchResult.do?tab=patent{app_no}"
                            st.markdown(f"[🔗 KIPRIS에서 이 특허 검색 결과 보기]({search_url})", unsafe_allow_html=True)
                            
                            st.divider()
                    else:
                        st.warning("검색 결과가 없습니다.")
                        st.info("💡 팁: 셀룰로오스, 프리믹스, 생분해성 포장재 같은 핵심 키워드를 포함해보세요.")
                else:
                    st.error(f"API 호출 실패: {response.status_code}")
            except Exception as e:
                st.error(f"오류 발생: {str(e)}")