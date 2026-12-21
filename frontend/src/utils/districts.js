/* 南昌市九区县边界：本地 GeoJSON（DataV 行政区划数据），用于行政区高亮。 */
import geo from "./nanchangDistricts.json"
import { DISTRICT_NAMES } from "./filterOptions"

const NAMES = DISTRICT_NAMES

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

export { DISTRICT_NAMES } from "./filterOptions"

export const DISTRICT_BOUNDARIES = Object.fromEntries(
  geo.features
    .filter((feature) => NAMES.includes(feature.properties.name))
    .map((feature) => [feature.properties.name, ringsOf(feature)])
)
