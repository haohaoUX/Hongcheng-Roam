/* 高德 JS API 单例加载器：地图页与路线卡复用同一份脚本，不重复加载。 */
const AMAP_KEY = import.meta.env.VITE_AMAP_KEY
const AMAP_SECURITY = import.meta.env.VITE_AMAP_SECURITY

let loadingPromise = null

export function loadAMap() {
  if (typeof window === "undefined") return Promise.reject(new Error("无浏览器环境"))
  if (window.AMap) return Promise.resolve(window.AMap)
  if (!AMAP_KEY) return Promise.reject(new Error("未配置 VITE_AMAP_KEY"))
  if (loadingPromise) return loadingPromise

  if (AMAP_SECURITY) {
    window._AMapSecurityConfig = { securityJsCode: AMAP_SECURITY }
  }
  loadingPromise = new Promise((resolve, reject) => {
    const existing = document.querySelector("script[data-hc-amap]")
    if (existing) {
      existing.addEventListener("load", () =>
        window.AMap ? resolve(window.AMap) : reject(new Error("高德 JS API 未就绪"))
      )
      existing.addEventListener("error", () =>
        reject(new Error("高德 JS API 加载失败，请检查网络或 Key 白名单"))
      )
      return
    }
    const script = document.createElement("script")
    script.dataset.hcAmap = "1"
    script.src = `https://webapi.amap.com/maps?v=2.0&key=${encodeURIComponent(AMAP_KEY)}`
    script.async = true
    script.onload = () =>
      window.AMap ? resolve(window.AMap) : reject(new Error("高德 JS API 未就绪"))
    script.onerror = () =>
      reject(new Error("高德 JS API 加载失败，请检查网络或 Key 白名单"))
    document.head.appendChild(script)
  })
  loadingPromise.catch(() => {
    loadingPromise = null
  })
  return loadingPromise
}