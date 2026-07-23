import geopandas as gpd

# SHP 파일 읽기
gdf = gpd.read_file(
    "BND_SIDO_PG.shp",
    encoding="cp949"
)

# WGS84 좌표계로 변환
gdf = gdf.to_crs(epsg=4326)

# 도형 단순화 (정점 수 대폭 축소)
gdf.geometry = gdf.geometry.simplify(
    tolerance=0.0005,  # 약 50m 수준
    preserve_topology=True
)

# GeoJSON 변환 (좌표 정밀도 4자리)
gdf.to_file(
    "korea_sido_only.geojson",
    driver="GeoJSON",
    encoding="utf-8"
)

print("변환 완료")