import { useEffect } from 'react'
import { useState } from 'react'
import { Plus, Pencil, Trash2, Search, Power, RotateCcw, Eye, EyeOff } from 'lucide-react'
import { adminService } from '../../services/adminService'
import { useDebounce } from '../../hooks/useDebounce'
import { SkeletonTable } from '../../components/ui/Skeleton'
import { FieldError } from '../../hooks/useFormValidation.tsx'
import Modal from '../../components/ui/Modal'
import Pagination from '../../components/ui/Pagination'
import type { User } from '../../types'
import toast from 'react-hot-toast'
import { useAuthStore } from '../../stores/authStore'

export default function UsuariosPage() {
  const { user: currentUser } = useAuthStore()
  const [users, setUsers] = useState<User[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [showConfirmModal, setShowConfirmModal] = useState(false)
  const [confirmAction, setConfirmAction] = useState<'activate' | 'deactivate' | null>(null)
  const [confirmUser, setConfirmUser] = useState<User | null>(null)
  const [editingUser, setEditingUser] = useState<User | null>(null)
  const [formData, setFormData] = useState({ email: '', password: '', full_name: '', role: 'assistant' as string })
  const [formErrors, setFormErrors] = useState<Record<string, string>>({})
  const [showPassword, setShowPassword] = useState(false)
  const debouncedSearch = useDebounce(search, 400)
  const limit = 10

  const loadUsers = async () => {
    setLoading(true)
    try {
      const res = await adminService.listUsers(page, limit, debouncedSearch || undefined)
      setUsers(res.items)
      setTotal(res.total)
    } catch { console.error('Error al cargar usuarios') }
    setLoading(false)
  }

  useEffect(() => { loadUsers() }, [page, debouncedSearch])
  useEffect(() => { setPage(1) }, [debouncedSearch])

  const handleSubmit = async () => {
    const errs: Record<string, string> = {}
    if (!formData.full_name.trim()) errs.full_name = 'Nombre requerido'
    if (!formData.email.trim()) errs.email = 'Email requerido'
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) errs.email = 'Email inválido'
    if (!editingUser && !formData.password.trim()) errs.password = 'Contraseña requerida'
    setFormErrors(errs)
    if (Object.keys(errs).length > 0) return
    try {
      if (editingUser) {
        const payload: Record<string, unknown> = { full_name: formData.full_name, email: formData.email, role: formData.role }
        if (formData.password) payload.password = formData.password
        await adminService.updateUser(editingUser.id, payload)
        toast.success('Usuario actualizado')
      } else {
        await adminService.createUser(formData as { email: string; password: string; full_name: string; role: string })
        toast.success('Usuario creado')
      }
      setShowModal(false)
      setEditingUser(null)
      setFormData({ email: '', password: '', full_name: '', role: 'assistant' })
      loadUsers()
    } catch { toast.error('Error al guardar usuario') }
  }

  const handleEdit = (user: User) => {
    setEditingUser(user)
    setFormData({ email: user.email, password: '', full_name: user.full_name, role: user.role })
    setShowModal(true)
  }

  const handleActivate = async (id: string) => {
    try {
      await adminService.activateUser(id)
      toast.success('Usuario activado')
      loadUsers()
    } catch { toast.error('Error al activar usuario') }
  }

  const openConfirmModal = (action: 'activate' | 'deactivate', user: User) => {
    setConfirmAction(action)
    setConfirmUser(user)
    setShowConfirmModal(true)
  }

  const handleConfirmAction = async () => {
    if (!confirmUser || !confirmAction) return
    try {
      if (confirmAction === 'deactivate') {
        await adminService.deleteUser(confirmUser.id)
        toast.success('Usuario desactivado')
      } else {
        await adminService.activateUser(confirmUser.id)
        toast.success('Usuario activado')
      }
      loadUsers()
    } catch { toast.error(`Error al ${confirmAction === 'deactivate' ? 'desactivar' : 'activar'} usuario`) }
    finally {
      setShowConfirmModal(false)
      setConfirmAction(null)
      setConfirmUser(null)
    }
  }

  const openCreate = () => {
    setEditingUser(null)
    setFormData({ email: '', password: '', full_name: '', role: 'assistant' })
    setShowPassword(false)
    setShowModal(true)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Usuarios</h1>
          <p className="text-gray-500 mt-1">Gestión de usuarios del sistema ({total} total)</p>
        </div>
        <button onClick={openCreate} className="btn-primary">
          <Plus size={18} />
          Nuevo Usuario
        </button>
      </div>

      <div className="relative">
        <Search size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-400" />
        <input className="input pl-10" placeholder="Buscar por nombre o email..." value={search} onChange={(e) => setSearch(e.target.value)} />
      </div>

      <div className="card overflow-hidden p-0">
        {loading ? (
          <SkeletonTable rows={5} cols={5} />
        ) : (<>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-50">
              <tr>
                <th className="text-left px-4 py-3 font-medium text-gray-500">Nombre</th>
                <th className="text-left px-4 py-3 font-medium text-gray-500">Email</th>
                <th className="text-left px-4 py-3 font-medium text-gray-500">Rol</th>
                <th className="text-left px-4 py-3 font-medium text-gray-500">Estado</th>
                <th className="text-right px-4 py-3 font-medium text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {users.length === 0 ? (
                <tr><td colSpan={5} className="text-center py-8 text-gray-400">Sin usuarios</td></tr>
              ) : users.map((u) => (
                <tr key={u.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 font-medium">{u.full_name}</td>
                  <td className="px-4 py-3 text-gray-500">{u.email}</td>
                  <td className="px-4 py-3">
                    <span className="badge bg-primary-100 text-primary-700 capitalize">{u.role.replace('_', ' ')}</span>
                  </td>
                  <td className="px-4 py-3">
                    <span className={`badge ${u.is_active ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                      {u.is_active ? 'Activo' : 'Inactivo'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button onClick={() => handleEdit(u)} className="btn btn-sm btn-secondary mr-2">
                      <Pencil size={14} />
                    </button>
                    {u.is_active ? (
                      // Usuario activo: botón desactivar (solo si no es el admin actual)
                      currentUser?.id !== u.id ? (
                        <button
                          onClick={() => openConfirmModal('deactivate', u)}
                          className="btn btn-sm btn-danger"
                          title="Desactivar"
                        >
                          <Trash2 size={14} />
                        </button>
                      ) : null
                    ) : (
                      // Usuario inactivo: botón activar
                      <button
                        onClick={() => openConfirmModal('activate', u)}
                        className="btn btn-sm btn-success"
                        title="Activar"
                      >
                        <RotateCcw size={14} />
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        </>)}
      </div>

      <Pagination page={page} total={total} limit={limit} onChange={setPage} />

      <Modal open={showModal} onClose={() => setShowModal(false)} title={editingUser ? 'Editar Usuario' : 'Nuevo Usuario'}>
            <div className="space-y-4">
              <div>
                <label className="label">Nombre Completo <span className="text-red-500">*</span></label>
                <input className={`input ${formErrors.full_name ? 'border-red-400' : ''}`} value={formData.full_name} onChange={(e) => { setFormData({ ...formData, full_name: e.target.value }); setFormErrors((p) => { const n = { ...p }; delete n.full_name; return n }) }} required />
                <FieldError message={formErrors.full_name} />
              </div>
              <div>
                <label className="label">Email <span className="text-red-500">*</span></label>
                <input type="email" className={`input ${formErrors.email ? 'border-red-400' : ''}`} value={formData.email} onChange={(e) => { setFormData({ ...formData, email: e.target.value }); setFormErrors((p) => { const n = { ...p }; delete n.email; return n }) }} required />
                <FieldError message={formErrors.email} />
              </div>
              <div>
                <label className="label">{editingUser ? 'Nueva Contraseña (dejar vacío para mantener)' : 'Contraseña'} <span className="text-red-500">*</span></label>
                <div className="relative">
                  <input
                    type={showPassword ? 'text' : 'password'}
                    className={`input ${formErrors.password ? 'border-red-400' : ''} pr-10`}
                    value={formData.password}
                    onChange={(e) => { setFormData({ ...formData, password: e.target.value }); setFormErrors((p) => { const n = { ...p }; delete n.password; return n }) }}
                    required={!editingUser}
                  />
                  <button
                    type="button"
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 focus:outline-none"
                    onMouseDown={() => setShowPassword(true)}
                    onMouseUp={() => setShowPassword(false)}
                    onMouseLeave={() => setShowPassword(false)}
                    onTouchStart={() => setShowPassword(true)}
                    onTouchEnd={() => setShowPassword(false)}
                    aria-label={showPassword ? 'Ocultar contraseña' : 'Mostrar contraseña'}
                  >
                    {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
                <FieldError message={formErrors.password} />
              </div>
              <div>
                <label className="label">Rol</label>
                <select className="input" value={formData.role} onChange={(e) => setFormData({ ...formData, role: e.target.value })}>
                  <option value="admin">Admin</option>
                  <option value="veterinarian">Veterinario/a</option>
                  <option value="assistant">Asistente</option>
                </select>
              </div>
              <div className="flex justify-end gap-3 pt-2">
                <button onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
                <button onClick={handleSubmit} className="btn-primary">{editingUser ? 'Actualizar' : 'Crear'}</button>
              </div>
            </div>
      </Modal>

      {/* Modal de confirmación para activar/desactivar */}
      <Modal
        open={showConfirmModal}
        onClose={() => { setShowConfirmModal(false); setConfirmAction(null); setConfirmUser(null); }}
        title={confirmAction === 'deactivate' ? '¿Desactivar usuario?' : '¿Activar usuario?'}
        size="sm"
      >
        <div className="space-y-4">
          <p className="text-sm text-gray-600">
            {confirmAction === 'deactivate'
              ? `¿Estás seguro de que deseas desactivar a <strong>${confirmUser?.full_name}</strong>? El usuario no podrá iniciar sesión, pero sus registros se mantendrán.`
              : `¿Estás seguro de que deseas activar a <strong>${confirmUser?.full_name}</strong>? El usuario podrá volver a iniciar sesión en el sistema.`}
          </p>
          <div className="flex justify-end gap-3 pt-2">
            <button onClick={() => { setShowConfirmModal(false); setConfirmAction(null); setConfirmUser(null); }} className="btn-secondary">
              Cancelar
            </button>
            <button
              onClick={handleConfirmAction}
              className={`btn ${confirmAction === 'deactivate' ? 'btn-danger' : 'btn-success'}`}
            >
              {confirmAction === 'deactivate' ? 'Desactivar' : 'Activar'}
            </button>
          </div>
        </div>
      </Modal>
    </div>
  )
}