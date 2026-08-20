package com.floraai.dto

data class InferencePredictionResponse(
    val disease: String,
    val confidence: Double,
    val top5: List<InferenceTop5Entry>,
)