package com.floraai.web

import com.floraai.dto.DiseaseResponse
import com.floraai.service.DiseaseService
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PathVariable
import org.springframework.web.bind.annotation.RequestMapping
import org.springframework.web.bind.annotation.RestController

@RestController
@RequestMapping("/api/v1/diseases")
class DiseaseController(
    private val diseaseService: DiseaseService,
) {
    @GetMapping("/{code}")
    fun getDisease(@PathVariable code: String): DiseaseResponse = diseaseService.getDisease(code)
}
