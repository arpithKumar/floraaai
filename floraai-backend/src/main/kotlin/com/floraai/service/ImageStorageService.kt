package com.floraai.service

import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Service
import software.amazon.awssdk.core.sync.RequestBody
import software.amazon.awssdk.services.s3.S3Client
import software.amazon.awssdk.services.s3.model.PutObjectRequest
import java.util.UUID

@Service
class ImageStorageService(
    private val s3Client: S3Client,
    @Value($$"${floraai.storage.bucket}") private val bucket: String,
) {
    fun upload(userId: UUID, imageBytes: ByteArray, contentType: String): String {
        val extension = if (contentType == "image/png") "png" else "jpg"
        val objectKey = "scans/$userId/${UUID.randomUUID()}.$extension"

        s3Client.putObject(
            PutObjectRequest.builder()
                .bucket(bucket)
                .key(objectKey)
                .contentType(contentType)
                .build(),
            RequestBody.fromBytes(imageBytes),
        )

        return objectKey
    }
}