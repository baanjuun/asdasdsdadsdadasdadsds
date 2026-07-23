import json
import os
import pandas as pd
import streamlit as st
import plotly.express as px


st.set_page_config(
    page_title="대한민국 지도",
    layout="wide"
)


st.title("대한민국 시도 선택")


MAX_SIZE_MB = 10


# -----------------------------
# GeoJSON 안전 로딩
# -----------------------------
def load_geojson_safe(path):

    file_size = os.path.getsize(path) / (1024 * 1024)

    if file_size > MAX_SIZE_MB:
        st.error(
            f"GeoJSON 파일 크기 초과: {file_size:.1f}MB "
            f"(제한 {MAX_SIZE_MB}MB)"
        )
        st.stop()


    try:
        with open(
            path,
            "r",
            encoding="utf-8"
        ) as f:

            data = json.load(f)


    except Exception:

        st.error(
            "GeoJSON 파일 읽기 실패. "
            "깨진 데이터가 포함되어 있을 수 있습니다."
        )

        st.stop()


    # 깨진 feature 제거
    valid_features = []

    for feature in data.get("features", []):

        try:

            if (
                "geometry" not in feature
                or "properties" not in feature
            ):
                continue


            if (
                feature["geometry"] is None
            ):
                continue


            valid_features.append(feature)


        except Exception:

            continue



    data["features"] = valid_features


    return data



geojson = load_geojson_safe(
    "korea_sido_only.geojson"
)



# -----------------------------
# 속성명 찾기
# -----------------------------
properties = geojson["features"][0]["properties"]


keys = [
    "CTP_KOR_NM",
    "CTPRVN_NM",
    "SIDO_NM",
    "sidonm",
    "NAME"
]


name_key = None


for k in keys:

    if k in properties:

        name_key = k
        break



if name_key is None:

    st.error(
        "시도 이름 컬럼 없음"
    )

    st.write(properties)

    st.stop()



# -----------------------------
# DataFrame 생성
# -----------------------------
df = pd.DataFrame(
    {
        "name":
        [
            f["properties"][name_key]
            for f in geojson["features"]
        ],

        "value":
        [
            1
            for _ in geojson["features"]
        ]
    }
)



# -----------------------------
# 지도 생성
# -----------------------------
fig = px.choropleth(

    df,

    geojson=geojson,

    locations="name",

    featureidkey=
    f"properties.{name_key}",

    color="value",

    color_continuous_scale="Blues"

)



fig.update_geos(

    fitbounds="locations",

    visible=False

)



fig.update_layout(

    margin=dict(
        l=0,
        r=0,
        t=0,
        b=0
    ),

    coloraxis_showscale=False

)



# -----------------------------
# 출력
# -----------------------------
event = st.plotly_chart(

    fig,

    use_container_width=True,

    on_select="rerun"

)



if event and event["selection"]["points"]:

    region = (
        event["selection"]
        ["points"][0]
        ["location"]
    )

    st.success(
        f"선택한 지역 : {region}"
    )

else:

    st.info(
        "지도를 클릭하세요."
    )