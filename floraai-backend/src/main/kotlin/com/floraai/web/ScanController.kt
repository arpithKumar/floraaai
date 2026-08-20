package com.floraai.web

import com.floraai.dto.ScanResponse
import com.floraai.entity.User
import com.floraai.service.ScanService
import org.springframework.data.domain.Page
import org.springframework.data.domain.Pageable
import org.springframework.http.HttpStatus
import org.springframework.http.ResponseEntity
import org.springframework.security.core.annotation.AuthenticationPrincipal
import org.springframework.web.bind.annotation.*
import org.springframework.web.multipart.MultipartFile
import java.util.UUID

@RestController
@RequestMapping("/api/v1/scans")
class ScanController(
    private val scanService: ScanService,
) {
    @PostMapping(consumes = ["multipart/form-data"])
    fun createScan(
        @AuthenticationPrincipal user: User,
        @RequestParam("file") file: MultipartFile,
        @RequestParam("plantId", required = false) plantId: UUID?,
    ): ResponseEntity<ScanResponse> {
        val response = scanService.createScan(
            user = user,
            imageBytes = file.bytes,
            filename = file.originalFilename ?: "upload.jpg",
            contentType = file.contentType ?: "image/jpeg",
            plantId = plantId,
        )
        return ResponseEntity.status(HttpStatus.CREATED).body(response)
    }

    @GetMapping
    fun listScans(@AuthenticationPrincipal user: User, pageable: Pageable): Page<ScanResponse> =
        scanService.listScans(user, pageable)

    @GetMapping("/{id}")
    fun getScan(@AuthenticationPrincipal user: User, @PathVariable id: UUID): ScanResponse =
        scanService.getScan(user, id)
}