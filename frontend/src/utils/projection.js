/* 模拟地图投影：把 GCJ-02 经纬度线性映射为画布百分比坐标 */
const BOUNDS = {
  minLng: 115.70,
  maxLng: 116.02,
  minLat: 28.55,
  maxLat: 29.06,
}

export function project(lng, lat) {
  const x =
    ((lng - BOUNDS.minLng) / (BOUNDS.maxLng - BOUNDS.minLng)) * 100
  const y =
    (1 - (lat - BOUNDS.minLat) / (BOUNDS.maxLat - BOUNDS.minLat)) * 100
  return { x, y }
}
