package com.floraai.service

import com.floraai.dto.DiseaseResponse
import com.floraai.exception.ResourceNotFoundException
import com.floraai.repository.DiseaseRepository
import org.springframework.stereotype.Service

@Service
class DiseaseService(
    private val diseaseRepository: DiseaseRepository,
) {
    fun getDisease(code: String): DiseaseResponse {
        val disease = diseaseRepository.findById(code)
            .orElseThrow { ResourceNotFoundException("Disease", code) }

        return DiseaseResponse(
            code = disease.code,
            displayName = disease.displayName,
            description = disease.description,
            treatmentMd = disease.treatmentMd,
            materialsMd = disease.materialsMd,
            preventionMd = disease.preventionMd,
        )
    }
}
