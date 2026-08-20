package com.floraai.service

import com.floraai.client.InferenceClient
import com.floraai.dto.ScanResponse
import com.floraai.entity.Scan
import com.floraai.entity.ScanSeverity
import com.floraai.entity.User
import com.floraai.exception.ForbiddenException
import com.floraai.exception.ResourceNotFoundException
import com.floraai.mapper.toResponse
import com.floraai.repository.DiseaseRepository
import com.floraai.repository.PlantRepository
import com.floraai.repository.ScanRepository
import org.springframework.data.domain.Page
import org.springframework.data.domain.Pageable
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional
import java.util.UUID

@Service
class ScanService(
    private val scanRepository: ScanRepository,
    private val plantRepository: PlantRepository,
    private val diseaseRepository: DiseaseRepository,
    private val inferenceClient: InferenceClient,
    private val imageStorageService: ImageStorageService,
) {
    @Transactional
    fun createScan(
        user: User,
        imageBytes: ByteArray,
        filename: String,
        contentType: String,
        plantId: UUID?,
    ): ScanResponse {
        val plant = plantId?.let { id ->
            val found = plantRepository.findById(id)
                .orElseThrow { ResourceNotFoundException("Plant", id.toString()) }
            if (found.user.id != user.id) throw ForbiddenException("Plant does not belong to this user")
            found
        }

        val prediction = inferenceClient.predict(imageBytes, filename)

        val disease = diseaseRepository.findById(prediction.disease)
            .orElseThrow { IllegalStateException("Unknown disease code returned by model: ${prediction.disease}") }

        val objectKey = imageStorageService.upload(user.id!!, imageBytes, contentType)

        val scan = scanRepository.save(
            Scan(
                user = user,
                plant = plant,
                imageObjectKey = objectKey,
                disease = disease,
                confidence = prediction.confidence,
                severity = deriveSeverity(prediction.disease),
            )
        )

        return scan.toResponse()
    }

    fun getScan(user: User, scanId: UUID): ScanResponse {
        val scan = scanRepository.findById(scanId)
            .orElseThrow { ResourceNotFoundException("Scan", scanId.toString()) }
        if (scan.user.id != user.id) throw ForbiddenException("Scan does not belong to this user")
        return scan.toResponse()
    }

    fun listScans(user: User, pageable: Pageable): Page<ScanResponse> =
        scanRepository.findByUserId(user.id!!, pageable).map { it.toResponse() }

    // Deliberately conservative: the model classifies disease *type*, not
    // severity — it can't currently distinguish a mild case from a severe
    // one. Defaulting every non-healthy result to SEVERE errs toward taking
    // a real diagnosis seriously rather than risking an unfounded "mild"
    // label. True severity grading is future work (closer to the Recovery
    // Tracking feature), not something to fake here.
    private fun deriveSeverity(diseaseCode: String): ScanSeverity =
        if (diseaseCode.endsWith("healthy", ignoreCase = true)) ScanSeverity.HEALTHY else ScanSeverity.SEVERE

}