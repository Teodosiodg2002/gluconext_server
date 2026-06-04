import { describe, expect, it } from 'vitest'
import { UserSchema } from '@/types/User'

describe('UserSchema', () => {
  it('acepta usuario con email válido', () => {
    const user = {
      id: 'doc-1',
      name: 'Luis',
      surname: 'Pérez',
      email: 'luis@hospital.example',
    }
    expect(UserSchema.safeParse(user).success).toBe(true)
  })

  it('rechaza email inválido', () => {
    const user = {
      id: 'doc-1',
      name: 'Luis',
      surname: 'Pérez',
      email: 'no-es-email',
    }
    expect(UserSchema.safeParse(user).success).toBe(false)
  })
})
