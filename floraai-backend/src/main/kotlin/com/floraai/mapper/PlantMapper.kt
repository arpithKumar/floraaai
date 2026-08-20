package com.floraai.mapper

import com.floraai.dto.PlantResponse
import com.floraai.entity.Plant

fun Plant.toResponse() = PlantResponse(
    id = id!!,
    nickname = nickname,
    species = species,
    createdAt = createdAt,
)