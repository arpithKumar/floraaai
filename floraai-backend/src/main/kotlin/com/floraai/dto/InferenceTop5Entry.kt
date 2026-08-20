package com.floraai.dto

data class InferenceTop5Entry(
    val label: String,
    val confidence: Double,
)