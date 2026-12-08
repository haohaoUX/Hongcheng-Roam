/* 南昌市六区边界：本地 GeoJSON（DataV 行政区划数据），用于行政区高亮。 */
import geo from "./nanchangDistricts.json"

const NAMES = [
  "东湖区",
  "西湖区",
  "红谷滩区",
  "青云谱区",
  "青山湖区",
  "新建区",
]

function ringsOf(feature) {
  const polygons =
    feature.geometry.type === "MultiPolygon"
      ? feature.geometry.coordinates
      : [feature.geometry.coordinates]
  const rings = []
  polygons.forEach((polygon) => {
    polygon.forEach((ring) => {
      if (ring?.length) rings.push(ring)
    })
  })
  return rings
}

export const DISTRICT_NAMES = NAMES

export const DISTRICT_BOUNDARIES = Object.fromEntries(
  geo.features
    .filter((feature) => NAMES.includes(feature.properties.name))
    .map((feature) => [feature.properties.name, ringsOf(feature)])
)
