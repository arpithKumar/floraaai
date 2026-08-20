package com.floraai.service

import com.floraai.dto.AuthResponse
import com.floraai.dto.LoginRequest
import com.floraai.dto.RegisterRequest
import com.floraai.entity.RefreshToken
import com.floraai.entity.User
import com.floraai.exception.EmailAlreadyRegisteredException
import com.floraai.exception.InvalidCredentialsException
import com.floraai.exception.InvalidRefreshTokenException
import com.floraai.repository.RefreshTokenRepository
import com.floraai.repository.UserRepository
import com.floraai.security.JwtService
import org.springframework.security.crypto.password.PasswordEncoder
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional
import java.security.MessageDigest
import java.security.SecureRandom
import java.time.OffsetDateTime
import java.util.Base64

@Service
class AuthService(
    private val userRepository: UserRepository,
    private val refreshTokenRepository: RefreshTokenRepository,
    private val passwordEncoder: PasswordEncoder,
    private val jwtService: JwtService,
) {
    @Transactional
    fun register(request: RegisterRequest): AuthResponse {
        if (userRepository.findByEmail(request.email) != null) {
            throw EmailAlreadyRegisteredException(request.email)
        }

        val user = userRepository.save(
            User(
                email = request.email,
                passwordHash = passwordEncoder.encode(request.password)
                    ?: error("Password encoder returned null unexpectedly"),
            )
        )

        return issueTokens(user)
    }

    @Transactional
    fun login(request: LoginRequest): AuthResponse {
        val user = userRepository.findByEmail(request.email)
            ?: throw InvalidCredentialsException()

        if (!passwordEncoder.matches(request.password, user.passwordHash)) {
            throw InvalidCredentialsException()
        }

        return issueTokens(user)
    }

    @Transactional
    fun refresh(rawRefreshToken: String): AuthResponse {
        val stored = refreshTokenRepository.findByTokenHash(hashToken(rawRefreshToken))
            ?: throw InvalidRefreshTokenException("not found")

        if (stored.revokedAt != null) throw InvalidRefreshTokenException("revoked")
        if (stored.expiresAt.isBefore(OffsetDateTime.now())) throw InvalidRefreshTokenException("expired")

        return issueTokens(stored.user)
    }

    private fun issueTokens(user: User): AuthResponse {
        // Safe: user is always freshly loaded or just-saved here, so it always has an id.
        val accessToken = jwtService.generateAccessToken(user.id!!, user.email)
        val rawRefreshToken = generateOpaqueToken()

        refreshTokenRepository.save(
            RefreshToken(
                user = user,
                tokenHash = hashToken(rawRefreshToken),
                expiresAt = OffsetDateTime.now().plusDays(REFRESH_TOKEN_VALIDITY_DAYS),
            )
        )

        return AuthResponse(
            accessToken = accessToken,
            refreshToken = rawRefreshToken,
            expiresInSeconds = jwtService.accessTokenExpirySeconds(),
        )
    }

    private fun generateOpaqueToken(): String {
        val bytes = ByteArray(32)
        SecureRandom().nextBytes(bytes)
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes)
    }

    private fun hashToken(token: String): String {
        val digest = MessageDigest.getInstance("SHA-256").digest(token.toByteArray())
        return digest.joinToString("") { "%02x".format(it) }
    }

    companion object {
        private const val REFRESH_TOKEN_VALIDITY_DAYS = 30L
    }
}