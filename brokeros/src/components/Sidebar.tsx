'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import {
  Clock,
  Users2,
  Brain,
  UserPlus,
  MessageSquare,
  Calendar,
  BarChart3,
  Building2,
} from 'lucide-react'
import clsx from 'clsx'

const navItems = [
  { href: '/today', label: 'Hoy', icon: Clock },
  { href: '/alliances', label: 'Alianzas', icon: Users2 },
  { href: '/intelligence', label: 'Inteligencia', icon: Brain },
  { href: '/intake', label: 'Intake', icon: UserPlus },
  { href: '/messages', label: 'Mensajes', icon: MessageSquare },
  { href: '/calendar', label: 'Calendario', icon: Calendar },
  { href: '/metrics', label: 'Métricas', icon: BarChart3 },
]

export default function Sidebar() {
  const pathname = usePathname()

  return (
    <aside className="w-56 bg-gray-900 border-r border-gray-800 flex flex-col">
      {/* Brand */}
      <div className="px-5 py-6 border-b border-gray-800">
        <div className="flex items-center gap-2">
          <Building2 className="h-6 w-6 text-blue-400" />
          <span className="text-lg font-bold text-white tracking-tight">BrokerOS</span>
        </div>
        <p className="text-xs text-gray-500 mt-1">Sistema de gestión</p>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map(({ href, label, icon: Icon }) => {
          const isActive = pathname === href || pathname.startsWith(href + '/')
          return (
            <Link
              key={href}
              href={href}
              className={clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                isActive
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-400 hover:text-gray-100 hover:bg-gray-800'
              )}
            >
              <Icon className="h-4 w-4 flex-shrink-0" />
              {label}
            </Link>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="px-5 py-4 border-t border-gray-800">
        <p className="text-xs text-gray-600">v0.1.0</p>
      </div>
    </aside>
  )
}
