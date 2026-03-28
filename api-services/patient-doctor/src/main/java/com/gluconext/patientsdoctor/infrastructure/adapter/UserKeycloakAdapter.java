package com.gluconext.patientsdoctor.infrastructure.adapter;

import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.stream.Collectors;

import jakarta.ws.rs.NotFoundException;
import org.keycloak.admin.client.Keycloak;
import org.keycloak.representations.idm.RoleRepresentation;
import org.keycloak.representations.idm.UserRepresentation;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import jakarta.annotation.PreDestroy;

import com.gluconext.patientsdoctor.domain.model.Patient;
import com.gluconext.patientsdoctor.domain.port.UserPort;

@Component
public class UserKeycloakAdapter implements UserPort {

    private static final Logger log = LoggerFactory.getLogger(UserKeycloakAdapter.class);
    private static final int DEFAULT_RESOLVE_PARALLELISM = 20;

    private final Keycloak keycloak;
    private final String realm;
    private final ExecutorService resolveExecutor;

    public UserKeycloakAdapter(
        Keycloak keycloak,
        @Value("${keycloak.realm}") String realm,
        @Value("${keycloak.user-resolve-parallelism:" + DEFAULT_RESOLVE_PARALLELISM + "}") int resolveParallelism
    ) {
        this.keycloak = keycloak;
        this.realm = realm;
        this.resolveExecutor = Executors.newFixedThreadPool(Math.min(resolveParallelism, 100));
    }

    @PreDestroy
    public void shutdownExecutor() {
        resolveExecutor.shutdown();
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

    @Override
    public List<String> resolveToUserIds(List<String> patientUsernames) {
        if (patientUsernames == null || patientUsernames.isEmpty()) {
            return List.of();
        }
        List<CompletableFuture<String>> futures = patientUsernames.stream()
                .map(userName -> CompletableFuture.supplyAsync(
                        () -> resolveSingleToUserId(userName),
                        resolveExecutor))
                .collect(Collectors.toList());
        return futures.stream()
                .map(CompletableFuture::join)
                .collect(Collectors.toList());
    }


    private String resolveSingleToUserId(String identifier) {
        if (identifier == null || identifier.isBlank()) {
            return null;
        }
        String trimmed = identifier.trim();
        Patient byId = findUserById(trimmed);
        if (byId != null && !byId.id().isEmpty()) {
            return byId.id();
        }
        String byUsername = findUserIdByUsername(trimmed);
        if (byUsername != null) {
            return byUsername;
        }
        return findUserIdByEmail(trimmed);
    }

    private String findUserIdByEmail(String email) {
        log.debug("Buscando usuario por email en Keycloak: {}", email);
        if (email == null || email.isBlank() || !email.contains("@")) {
            return null;
        }
        List<UserRepresentation> users = keycloak.realm(realm).users().searchByEmail(email.trim(), true);
        if (users == null || users.isEmpty()) {
            log.debug("Usuario no encontrado por email en Keycloak: {}", email);
            return null;
        }
        log.debug("Usuario encontrado por email en Keycloak: {}", email);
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
