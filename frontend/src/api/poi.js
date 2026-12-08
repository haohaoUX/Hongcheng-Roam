import { get } from "./http"

export function fetchPois(params = {}) {
  const query = new URLSearchParams(
    Object.entries(params).filter(([, v]) => v !== "" && v != null)
  ).toString()
  return get(`/api/pois${query ? `?${query}` : ""}`)
}

export const fetchPoi = (id) => get(`/api/pois/${id}`)

export const fetchNearby = (id, radius = 1000, type = "") => {
  const params = new URLSearchParams({ radius: String(radius) })
  if (type) params.set("type", type)
  return get(`/api/pois/${id}/nearby?${params.toString()}`)
}
