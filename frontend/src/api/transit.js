import { get } from "./http"

export const fetchTransit = () => get("/api/transit")