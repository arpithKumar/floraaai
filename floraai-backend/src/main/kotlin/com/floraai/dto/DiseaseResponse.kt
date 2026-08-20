package com.floraai.dto

data class DiseaseResponse(
    val code: String,
    val displayName: String,
    val description: String,
    val treatmentMd: String,
    val materialsMd: String,
    val preventionMd: String,
)