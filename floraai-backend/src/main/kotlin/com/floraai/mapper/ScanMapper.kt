package com.floraai.mapper

import com.floraai.dto.ScanResponse
import com.floraai.entity.Scan

fun Scan.toResponse() = ScanResponse(
    id = id!!,
    plantId = plant?.id,
    disease = disease.code,
    diseaseDisplayName = disease.displayName,
    confidence = confidence,
    severity = severity.name,
    createdAt = createdAt,
)