package com.floraai.dto

import java.time.OffsetDateTime
import java.util.UUID

data class ScanResponse(
    val id: UUID,
    val plantId: UUID?,
    val disease: String,
    val diseaseDisplayName: String,
    val confidence: Double,
    val severity: String,
    val createdAt: OffsetDateTime,
)