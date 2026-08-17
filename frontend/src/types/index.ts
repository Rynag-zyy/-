export interface Activity {
  time?: string
  activity: string
  location?: string
  cost?: number
  tips?: string
}

export interface AttractionDetail {
  name: string
  address?: string
  visit_duration?: number
  description?: string
  category?: string
  ticket_price?: number
  reservation_required?: boolean
  reservation_tips?: string
}

export interface Meal {
  type?: string
  name: string
  description?: string
  estimated_cost?: number
}

export interface WeatherItem {
  date?: string
  day_weather?: string
  night_weather?: string
  day_temp?: string
  night_temp?: string
  day_wind?: string
}

export interface DayPlan {
  day: number
  date?: string
  weather?: WeatherItem
  description?: string
  transportation?: string
  accommodation?: string
  morning?: Activity
  afternoon?: Activity
  evening?: Activity
  attractions?: AttractionDetail[]
  meals?: Meal[]
  distance_km?: number
  dining?: { name: string; price: number; distance_km?: number; specialty?: string }[]
  hotel?: { name: string; price: number; distance_km?: number; specialty?: string }
}

export interface GraphCategory {
  name: string
}

export interface GraphNode {
  id: string
  name: string
  category: number
  symbolSize?: number
  itemStyle?: { color?: string }
  value?: string
}

export interface GraphEdge {
  source: string
  target: string
  label?: string
}

export interface KnowledgeGraphData {
  nodes: GraphNode[]
  edges: GraphEdge[]
  categories: GraphCategory[]
}

export interface Attraction {
  name: string
  address?: string
  category?: string
  price: number
  rating?: string
  longitude?: number
  latitude?: number
  description?: string
}

export interface PlanRequest {
  session_id: string
  destination: string
  days: number
  budget: number
  preferences: string[]
  start_date?: string
}

export interface PlanResult {
  session_id: string
  destination: string
  days: number
  budget: number
  preferences: string[]
  itinerary: DayPlan[]
  attractions: Attraction[]
  weather: WeatherItem[]
  budget_breakdown: Record<string, number>
  source: string
  suggestion: string
  tool_calls: string[]
  optimized?: boolean
  total_distance_km?: number
  optimization_note?: string
  graph?: KnowledgeGraphData
}

export interface SseEvent {
  step: string
  progress: number
  result?: PlanResult
  error?: boolean
}

export interface HealthInfo {
  status: string
  version: string
  services: Record<string, string>
}

export interface HistoryRow {
  id: number
  session_id: string
  destination: string
  days: number
  budget: number
  plan_json: string
  created_at: number
}

/** 行程卡片按天分色（与地图标记、时间线一致） */
export const DAY_COLORS = ['#ef4444', '#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#14b8a6', '#f97316']

export const DAY_LABELS = ['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7', 'Day 8']

export const COLOR_LEGEND = [
  { type: '景点', color: '#3b82f6' },
  { type: '餐饮', color: '#f59e0b' },
  { type: '住宿', color: '#8b5cf6' },
]