import { Menu } from 'lucide-react'
import { useUIStore } from '../../stores/uiStore'

export function Navbar() {
  const { toggleSidebar } = useUIStore()

  return (
    <header className="sticky top-0 z-30 h-16 bg-white border-b border-gray-200 flex items-center px-6 gap-4">
      <button
        onClick={toggleSidebar}
        className="text-gray-500 hover:text-gray-700 lg:hidden"
      >
        <Menu size={24} />
      </button>
      <div className="flex-1" />
    </header>
  )
}
