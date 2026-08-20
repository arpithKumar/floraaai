package com.floraai.security

import io.jsonwebtoken.Claims
import io.jsonwebtoken.Jwts
import io.jsonwebtoken.security.Keys
import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Component
import java.util.Date
import java.util.UUID
import javax.crypto.SecretKey

@Component
class JwtService(
    @Value($$"${floraai.jwt.secret}") secret: String,
    @Value($$"${floraai.jwt.access-token-expiration-minutes}") private val accessTokenExpirationMinutes: Long,
) {
    // HS256 requires a key of at least 256 bits (32 bytes) — Keys.hmacShaKeyFor
    // throws WeakKeyException at startup if the configured secret is shorter,
    // which is exactly the failure mode you want here (fail at boot, not on
    // the first login attempt).
    private val signingKey: SecretKey = Keys.hmacShaKeyFor(secret.toByteArray())

    fun generateAccessToken(userId: UUID, email: String): String {
        val now = Date()
        val expiry = Date(now.time + accessTokenExpirationMinutes * 60 * 1000)

        return Jwts.builder()
            .subject(userId.toString())
            .claim("email", email)
            .issuedAt(now)
            .expiration(expiry)
            .signWith(signingKey)
            .compact()
    }

    fun accessTokenExpirySeconds(): Long = accessTokenExpirationMinutes * 60

    fun extractUserId(token: String): UUID? =
        runCatching { UUID.fromString(parseClaims(token).subject) }.getOrNull()

    fun isValid(token: String): Boolean =
        runCatching { parseClaims(token) }.isSuccess

    private fun parseClaims(token: String): Claims =
        Jwts.parser()
            .verifyWith(signingKey)
            .build()
            .parseSignedClaims(token)
            .payload
}