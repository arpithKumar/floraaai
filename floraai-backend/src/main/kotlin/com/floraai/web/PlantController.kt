package com.floraai.web

import com.floraai.dto.CreatePlantRequest
import com.floraai.dto.PlantResponse
import com.floraai.dto.ScanResponse
import com.floraai.entity.User
import com.floraai.service.PlantService
import jakarta.validation.Valid
import org.springframework.data.domain.Page
import org.springframework.data.domain.Pageable
import org.springframework.http.HttpStatus
import org.springframework.http.ResponseEntity
import org.springframework.security.core.annotation.AuthenticationPrincipal
import org.springframework.web.bind.annotation.*
import java.util.UUID

@RestController
@RequestMapping("/api/v1/plants")
class PlantController(
    private val plantService: PlantService,
) {
    @PostMapping
    fun createPlant(
        @AuthenticationPrincipal user: User,
        @Valid @RequestBody request: CreatePlantRequest,
    ): ResponseEntity<PlantResponse> =
        ResponseEntity.status(HttpStatus.CREATED).body(plantService.createPlant(user, request))

    @GetMapping
    fun listPlants(@AuthenticationPrincipal user: User): List<PlantResponse> =
        plantService.listPlants(user)

    @GetMapping("/{id}/history")
    fun getPlantHistory(
        @AuthenticationPrincipal user: User,
        @PathVariable id: UUID,
        pageable: Pageable,
    ): Page<ScanResponse> = plantService.getPlantHistory(user, id, pageable)
}