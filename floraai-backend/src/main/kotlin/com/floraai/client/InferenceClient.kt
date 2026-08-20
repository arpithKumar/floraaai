package com.floraai.client

import com.floraai.dto.InferencePredictionResponse
import org.springframework.core.io.ByteArrayResource
import org.springframework.http.MediaType
import org.springframework.http.client.MultipartBodyBuilder
import org.springframework.stereotype.Component
import org.springframework.web.reactive.function.client.WebClient
import org.springframework.web.reactive.function.client.bodyToMono

@Component
class InferenceClient(
    private val inferenceServiceWebClient: WebClient,
) {
    fun predict(imageBytes: ByteArray, filename: String): InferencePredictionResponse {
        val multipartBody = MultipartBodyBuilder().apply {
            part("file", object : ByteArrayResource(imageBytes) {
                override fun getFilename(): String = filename
            })
        }.build()

        // .block() here is deliberate, not an oversight: webflux is only in this
        // project for WebClient's convenience as an HTTP client, not to make the
        // app reactive — the rest of the stack is plain Spring MVC, so converting
        // back to a synchronous call at this one boundary is the correct choice.
        return inferenceServiceWebClient.post()
            .uri("/predict")
            .contentType(MediaType.MULTIPART_FORM_DATA)
            .bodyValue(multipartBody)
            .retrieve()
            .bodyToMono<InferencePredictionResponse>()
            .block()
            ?: error("Inference service returned no response body")
    }
}