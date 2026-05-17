import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatCurrency(value: number): string {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: 2,
  }).format(value)
}

export function formatNumber(value: number): string {
  return new Intl.NumberFormat('en-IN').format(value)
}

export function formatPercentage(value: number): string {
  return `${value >= 0 ? '+' : ''}${value.toFixed(2)}%`
}

export function getStatusColor(value: number): string {
  if (value > 0) return 'text-green-400'
  if (value < 0) return 'text-red-400'
  return 'text-yellow-400'
}

export function formatTime(date: Date): string {
  return new Intl.DateTimeFormat('en-IN', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    timeZone: 'Asia/Kolkata'
  }).format(date)
}

export function debounce<T extends (...args: any[]) => any>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: NodeJS.Timeout | null = null
  
  return (...args: Parameters<T>) => {
    if (timeout) clearTimeout(timeout)
    timeout = setTimeout(() => func(...args), wait)
  }
}

export function throttle<T extends (...args: any[]) => any>(
  func: T,
  limit: number
): (...args: Parameters<T>) => void {
  let inThrottle: boolean
  
  return (...args: Parameters<T>) => {
    if (!inThrottle) {
      func(...args)
      inThrottle = true
      setTimeout(() => (inThrottle = false), limit)
    }
  }
}

export function calculatePnL(currentPrice: number, buyPrice: number, quantity: number): number {
  return (currentPrice - buyPrice) * quantity
}

export function calculatePnLPercentage(currentPrice: number, buyPrice: number): number {
  return ((currentPrice - buyPrice) / buyPrice) * 100
}

export function getMarketStatus(): 'open' | 'closed' | 'pre-open' | 'post-close' {
  const now = new Date()
  const hours = now.getHours()
  const minutes = now.getMinutes()
  const currentTime = hours * 60 + minutes

  // Market timings in IST (9:15 AM to 3:30 PM)
  const marketOpenTime = 9 * 60 + 15 // 9:15 AM
  const marketCloseTime = 15 * 60 + 30 // 3:30 PM
  const preOpenTime = 9 * 60 // 9:00 AM

  if (currentTime >= marketOpenTime && currentTime <= marketCloseTime) {
    return 'open'
  } else if (currentTime >= preOpenTime && currentTime < marketOpenTime) {
    return 'pre-open'
  } else {
    return 'closed'
  }
}

export function isMarketDay(): boolean {
  const now = new Date()
  const day = now.getDay()
  // Monday = 1, Sunday = 0
  return day >= 1 && day <= 5
}
