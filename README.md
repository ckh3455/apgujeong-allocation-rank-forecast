# Apgujeong Allocation Rank Forecast

압구정 분양 순위와 미래 배치도 조망각을 확인하기 위한 GitHub Pages용 정적 지도 앱입니다.

## Shared future-layout assets

2·4·5구역 유닛 GeoJSON은 이 저장소에 복사본을 두지 않고 아래 공개 버전 에셋을 직접 사용합니다.

- control: `ckh3455/apgujeong-data-platform`
- distribution: `ckh3455/APGUJEONG-VIEW/releases/future-layout/v1/`
- runtime: `index.html`의 2·4·5구역 `unitsUrl`

기존 로컬 유닛 파일과 v1을 비교한 결과는 `data/future_layout_v1_diff.json`에 남겨 두었습니다.
2·4·5구역 모두 geometry·동 구성·평형 구성은 동일했고, 2구역은 canonical v1의 층수 보정이 반영되어 총 floors 값이 기존과 달라졌습니다.

## Local files

- `index.html`: 메인 지도 앱
- `hangang_line_zone2.geojson`: 2구역 한강 조망라인
- `hangang_line_zone45.geojson`: 4·5구역 한강 조망라인
- `data/future_layout_v1_diff.json`: 과거 로컬 유닛과 canonical v1 비교 기록

## Notes

공유 유닛 데이터의 수정은 소비 앱별 복사본을 고치는 방식이 아니라 APGUJEONG-VIEW의 다음 versioned release를 발행한 뒤 소비 앱을 새 버전으로 전환하는 방식으로 관리합니다.
