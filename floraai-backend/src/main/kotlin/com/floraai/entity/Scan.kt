package com.floraai.entity


import jakarta.persistence.Column
import jakarta.persistence.Entity
import jakarta.persistence.EnumType
import jakarta.persistence.Enumerated
import jakarta.persistence.FetchType
import jakarta.persistence.GeneratedValue
import jakarta.persistence.GenerationType
import jakarta.persistence.Id
import jakarta.persistence.JoinColumn
import jakarta.persistence.ManyToOne
import jakarta.persistence.Table
import java.time.OffsetDateTime
import java.util.UUID

enum class ScanSeverity { HEALTHY, MILD, SEVERE }

@Entity
@Table(name = "scans")
class Scan(
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    val id: UUID? = null,

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user_id", nullable = false)
    var user: User,

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "plant_id")
    var plant: Plant? = null,

    @Column(name = "image_object_key", nullable = false, length = 512)
    var imageObjectKey: String,

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "disease_code", nullable = false)
    var disease: Disease,

    @Column(nullable = false)
    var confidence: Double,

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    var severity: ScanSeverity,

    @Column(name = "created_at", nullable = false, updatable = false)
    val createdAt: OffsetDateTime = OffsetDateTime.now(),
) {
    override fun equals(other: Any?): Boolean {
        if (this === other) return true
        if (other !is Scan) return false
        return id != null && id == other.id
    }

    override fun hashCode(): Int = javaClass.hashCode()
}