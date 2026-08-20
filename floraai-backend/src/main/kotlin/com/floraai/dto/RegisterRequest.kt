package com.floraai.dto

import jakarta.validation.constraints.Email
import jakarta.validation.constraints.NotBlank
import jakarta.validation.constraints.Size

data class RegisterRequest(
    @field:Email(message = "must be a valid email address")
    @field:NotBlank
    val email: String,

    @field:Size(min = 8, message = "password must be at least 8 characters")
    @field:NotBlank
    val password: String,
)