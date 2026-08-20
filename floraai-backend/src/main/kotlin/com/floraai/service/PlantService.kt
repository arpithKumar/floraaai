package com.floraai.service

import com.floraai.dto.CreatePlantRequest
import com.floraai.dto.PlantResponse
import com.floraai.dto.ScanResponse
import com.floraai.entity.Plant
import com.floraai.entity.User
import com.floraai.exception.ForbiddenException
import com.floraai.exception.ResourceNotFoundException
import com.floraai.mapper.toResponse
import com.floraai.repository.PlantRepository
import com.floraai.repository.ScanRepository
import org.springframework.data.domain.Page
import org.springframework.data.domain.Pageable
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional
import java.util.UUID

@Service
class PlantService(
    private val plantRepository: PlantRepository,
    private val scanRepository: ScanRepository,
) {
    @Transactional
    fun createPlant(user: User, request: CreatePlantRequest): PlantResponse =
        plantRepository.save(
            Plant(user = user, nickname = request.nickname, species = request.species)
        ).toResponse()

    fun listPlants(user: User): List<PlantResponse> =
        plantRepository.findByUserId(user.id!!).map { it.toResponse() }

    fun getPlantHistory(user: User, plantId: UUID, pageable: Pageable): Page<ScanResponse> {
        val plant = plantRepository.findById(plantId)
            .orElseThrow { ResourceNotFoundException("Plant", plantId.toString()) }
        if (plant.user.id != user.id) throw ForbiddenException("Plant does not belong to this user")

        return scanRepository.findByPlantId(plantId, pageable).map { it.toResponse() }
    }
}