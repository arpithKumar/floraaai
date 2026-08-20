package com.floraai.repository

import com.floraai.entity.Scan
import org.springframework.data.domain.Page
import org.springframework.data.domain.Pageable
import org.springframework.data.jpa.repository.JpaRepository
import java.util.UUID

interface ScanRepository : JpaRepository<Scan, UUID> {
    fun findByUserId(userId: UUID, pageable: Pageable): Page<Scan>
    fun findByPlantId(plantId: UUID, pageable: Pageable): Page<Scan>
}