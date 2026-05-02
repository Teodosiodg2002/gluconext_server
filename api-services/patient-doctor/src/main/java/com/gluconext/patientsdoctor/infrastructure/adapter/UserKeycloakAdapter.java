package com.gluconext.patientsdoctor.infrastructure.adapter;

import java.util.List;
import java.util.stream.Collectors;

import jakarta.ws.rs.NotFoundException;
import org.keycloak.admin.client.Keycloak;
import org.keycloak.representations.idm.RoleRepresentation;
import org.keycloak.representations.idm.UserRepresentation;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.port.UserPort;

@Component
public class UserKeycloakAdapter implements UserPort {

    private static final Logger log = LoggerFactory.getLogger(UserKeycloakAdapter.class);

    private final Keycloak keycloak;
    private final String realm;

    public UserKeycloakAdapter(
            Keycloak keycloak,
            @Value("${keycloak.realm}") String realm) {
        this.keycloak = keycloak;
        this.realm = realm;
    }

    @Override
    public List<Patient> findUsers() {
        List<UserRepresentation> users = keycloak.realm(realm).users().list();
        return users.stream()
                .map(this::toPatient)
                .collect(Collectors.toList());
    }

    @Override
    public Patient findUserById(String userId) {
        try {
            UserRepresentation user = keycloak.realm(realm).users().get(userId).toRepresentation();
            return toPatient(user);
        } catch (NotFoundException e) {
            log.debug("Usuario no encontrado en Keycloak: {}", userId);
            return null;
        }
    }

    @Override
    public String findUserIdByUsername(String username) {
        if (username == null || username.isBlank()) {
            return null;
        }
        List<UserRepresentation> users = keycloak.realm(realm).users().searchByUsername(username, true);
        if (users == null || users.isEmpty()) {
            log.debug("Usuario no encontrado por username en Keycloak: {}", username);
            return null;
        }
        return users.get(0).getId();
    }

    private Patient toPatient(UserRepresentation user) {
        List<String> roles = getRealmRoleNames(user.getId());
        return new Patient(
                nullToEmpty(user.getId()),
                nullToEmpty(user.getFirstName()),
                nullToEmpty(user.getLastName()),
                nullToEmpty(user.getUsername()),
                nullToEmpty(user.getEmail()),
                roles != null ? roles : List.of());
    }

    private List<String> getRealmRoleNames(String userId) {
        try {
            List<RoleRepresentation> roles = keycloak.realm(realm).users().get(userId).roles().realmLevel().listEffective();
            if (roles != null && !roles.isEmpty()) {
                return roles.stream()
                        .map(RoleRepresentation::getName)
                        .filter(name -> name != null)
                        .collect(Collectors.toList());
            }
        } catch (Exception e) {
            log.debug("No se pudieron obtener roles para usuario {}: {}", userId, e.getMessage());
        }
        return List.of();
    }

    private static String nullToEmpty(String value) {
        return value != null ? value : "";
    }

}
