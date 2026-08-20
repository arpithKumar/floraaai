package com.floraai.dto

import jakarta.validation.constraints.NotBlank

data class CreatePlantRequest(
    @field:NotBlank
    val nickname: String,
    val species: String? = null,
)