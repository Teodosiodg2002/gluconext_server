package com.gluconext.patientsdoctor.infrastructure.adapter;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.lenient;
import static org.mockito.Mockito.when;

import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import jakarta.ws.rs.NotFoundException;
import org.keycloak.admin.client.Keycloak;
import org.keycloak.admin.client.resource.RealmResource;
import org.keycloak.admin.client.resource.RoleMappingResource;
import org.keycloak.admin.client.resource.RoleScopeResource;
import org.keycloak.admin.client.resource.UserResource;
import org.keycloak.admin.client.resource.UsersResource;
import org.keycloak.representations.idm.UserRepresentation;

import com.gluconext.patientsdoctor.domain.model.Patient;

@ExtendWith(MockitoExtension.class)
class UserKeycloakAdapterTest {

	private static final String REALM = "test-realm";

	@Mock
	private Keycloak keycloak;

	@Mock
	private RealmResource realmResource;

	@Mock
	private UsersResource usersResource;

	@Mock
	private UserResource userResource;

	@Mock
	private RoleMappingResource roleMappingResource;

	@Mock
	private RoleScopeResource roleScopeResource;

	private UserKeycloakAdapter adapter;

	@BeforeEach
	void setUp() {
		lenient().when(keycloak.realm(anyString())).thenReturn(realmResource);
		lenient().when(realmResource.users()).thenReturn(usersResource);
		lenient().when(userResource.roles()).thenReturn(roleMappingResource);
		lenient().when(roleMappingResource.realmLevel()).thenReturn(roleScopeResource);
		lenient().when(roleScopeResource.listEffective()).thenReturn(List.of());
		adapter = new UserKeycloakAdapter(keycloak, REALM, 2);
	}

	@Nested
	@DisplayName("findUsers")
	class FindUsers {

		@Test
		@DisplayName("mapea UserRepresentation a Patient correctamente")
		void mapsUserRepresentationToPatient() {
			// Arrange
			UserRepresentation userRep = new UserRepresentation();
			userRep.setId("1");
			userRep.setFirstName("Juan");
			userRep.setLastName("García");
			userRep.setUsername("juan");
			userRep.setEmail("juan@test.com");
			when(usersResource.list()).thenReturn(List.of(userRep));
			when(usersResource.get("1")).thenReturn(userResource);

			// Act
			List<Patient> result = adapter.findUsers();

			// Assert
			assertThat(result).hasSize(1);
			assertThat(result.get(0).id()).isEqualTo("1");
			assertThat(result.get(0).name()).isEqualTo("Juan");
			assertThat(result.get(0).lastName()).isEqualTo("García");
			assertThat(result.get(0).userName()).isEqualTo("juan");
			assertThat(result.get(0).email()).isEqualTo("juan@test.com");
		}
	}

	@Nested
	@DisplayName("findUserById")
	class FindUserById {

		@Test
		@DisplayName("devuelve Patient cuando el usuario existe")
		void returnsPatientWhenUserExists() {
			// Arrange
			UserRepresentation userRep = new UserRepresentation();
			userRep.setId("1");
			userRep.setFirstName("María");
			userRep.setLastName("López");
			userRep.setUsername("maria");
			userRep.setEmail("maria@test.com");
			when(usersResource.get("1")).thenReturn(userResource);
			when(userResource.toRepresentation()).thenReturn(userRep);

			// Act
			Patient result = adapter.findUserById("1");

			// Assert
			assertThat(result).isNotNull();
			assertThat(result.id()).isEqualTo("1");
			assertThat(result.name()).isEqualTo("María");
		}

		@Test
		@DisplayName("devuelve null cuando el usuario no existe (NotFoundException)")
		void returnsNullWhenUserNotFound() {
			// Arrange
			when(usersResource.get("999")).thenReturn(userResource);
			when(userResource.toRepresentation()).thenThrow(new NotFoundException("Not found"));

			// Act
			Patient result = adapter.findUserById("999");

			// Assert
			assertThat(result).isNull();
		}
	}

	@Nested
	@DisplayName("findUserIdByUsername")
	class FindUserIdByUsername {

		@Test
		@DisplayName("devuelve el id cuando el username existe")
		void returnsIdWhenUsernameExists() {
			// Arrange
			UserRepresentation userRep = new UserRepresentation();
			userRep.setId("123");
			when(usersResource.searchByUsername("juan", true)).thenReturn(List.of(userRep));

			// Act
			String result = adapter.findUserIdByUsername("juan");

			// Assert
			assertThat(result).isEqualTo("123");
		}

		@Test
		@DisplayName("devuelve null cuando el username es null")
		void returnsNullWhenUsernameIsNull() {
			// Act & Assert
			assertThat(adapter.findUserIdByUsername(null)).isNull();
		}

		@Test
		@DisplayName("devuelve null cuando el username está vacío")
		void returnsNullWhenUsernameIsBlank() {
			// Act & Assert
			assertThat(adapter.findUserIdByUsername("   ")).isNull();
		}

		@Test
		@DisplayName("devuelve null cuando no hay usuarios para el username")
		void returnsNullWhenNoUsersFound() {
			// Arrange
			when(usersResource.searchByUsername("unknown", true)).thenReturn(List.of());

			// Act & Assert
			assertThat(adapter.findUserIdByUsername("unknown")).isNull();
		}
	}

	@Nested
	@DisplayName("resolveToUserIds")
	class ResolveToUserIds {

		@Test
		@DisplayName("devuelve lista vacía cuando patientUsernames es null")
		void returnsEmptyWhenNull() {
			// Act & Assert
			assertThat(adapter.resolveToUserIds(null)).isEmpty();
		}

		@Test
		@DisplayName("devuelve lista vacía cuando patientUsernames está vacío")
		void returnsEmptyWhenEmpty() {
			// Act & Assert
			assertThat(adapter.resolveToUserIds(List.of())).isEmpty();
		}

		@Test
		@DisplayName("resuelve usernames a ids cuando no hay usuario con ese id en Keycloak")
		void resolvesUsernamesToIds() {
			// Arrange: resolve intenta primero GET por id; "u1"/"u2" no son ids válidos
			lenient().when(usersResource.get(anyString())).thenReturn(userResource);
			lenient().when(userResource.toRepresentation()).thenThrow(new NotFoundException("Not found"));
			UserRepresentation u1 = new UserRepresentation();
			u1.setId("1");
			UserRepresentation u2 = new UserRepresentation();
			u2.setId("2");
			when(usersResource.searchByUsername("u1", true)).thenReturn(List.of(u1));
			when(usersResource.searchByUsername("u2", true)).thenReturn(List.of(u2));

			// Act
			List<String> result = adapter.resolveToUserIds(List.of("u1", "u2"));

			// Assert
			assertThat(result).containsExactly("1", "2");
		}

		@Test
		@DisplayName("resuelve por id de Keycloak sin usar búsqueda por username")
		void resolvesByKeycloakUserId() {
			UserRepresentation userRep = new UserRepresentation();
			userRep.setId("keycloak-uuid-1");
			userRep.setUsername("invited_user");
			userRep.setEmail("x@test.com");
			when(usersResource.get(eq("keycloak-uuid-1"))).thenReturn(userResource);
			when(userResource.toRepresentation()).thenReturn(userRep);
			lenient().when(usersResource.searchByUsername("keycloak-uuid-1", true)).thenReturn(List.of());

			List<String> result = adapter.resolveToUserIds(List.of("keycloak-uuid-1"));

			assertThat(result).containsExactly("keycloak-uuid-1");
		}

		@Test
		@DisplayName("resuelve por email cuando no coincide id ni username")
		void resolvesByEmail() {
			UserRepresentation userRep = new UserRepresentation();
			userRep.setId("kc-email-1");
			when(usersResource.get("invited@test.com")).thenReturn(userResource);
			when(userResource.toRepresentation()).thenThrow(new NotFoundException("Not found"));
			when(usersResource.searchByUsername("invited@test.com", true)).thenReturn(List.of());
			when(usersResource.searchByEmail("invited@test.com", true)).thenReturn(List.of(userRep));

			List<String> result = adapter.resolveToUserIds(List.of("invited@test.com"));

			assertThat(result).containsExactly("kc-email-1");
		}
	}
}
