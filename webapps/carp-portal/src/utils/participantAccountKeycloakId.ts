import type { ParticipantAccount } from '@carp-dk/client';

/**
 * UUID de usuario Keycloak desde `ParticipantAccount.id` (API Account).
 * El cliente puede exponer `id` como string o como UUID CARP con `stringRepresentation`.
 */
export function getKeycloakUserId(participant: ParticipantAccount): string {
  const raw = participant.id as unknown;
  if (typeof raw === 'string') {
    return raw.trim();
  }
  if (typeof raw === 'object' && raw !== null && 'stringRepresentation' in raw) {
    return String((raw as { stringRepresentation: string }).stringRepresentation).trim();
  }
  return String(raw).trim();
}
