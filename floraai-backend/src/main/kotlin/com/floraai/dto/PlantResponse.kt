package com.floraai.dto

import java.time.OffsetDateTime
import java.util.UUID

data class PlantResponse(
    val id: UUID,
    val nickname: String,
    val species: String?,
    val createdAt: OffsetDateTime,
)