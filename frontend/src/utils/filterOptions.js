/* 筛选面板与本地状态共用的筛选项定义 */
export const POI_TYPES = [
  { value: "spot", label: "景点" },
  { value: "food", label: "正餐美食" },
  { value: "leisure", label: "休闲市集小店" },
  { value: "facility", label: "配套服务" },
]

export const POI_TYPE_VALUES = POI_TYPES.map((t) => t.value)

export const DISTRICT_NAMES = [
  "东湖区",
  "西湖区",
  "红谷滩区",
  "青云谱区",
  "青山湖区",
  "新建区",
  "南昌县",
  "进贤县",
  "安义县",
]