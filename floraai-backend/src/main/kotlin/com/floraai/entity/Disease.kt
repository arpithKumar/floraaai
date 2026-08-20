package com.floraai.entity


import jakarta.persistence.Column
import jakarta.persistence.Entity
import jakarta.persistence.Id
import jakarta.persistence.Table
import java.time.OffsetDateTime

@Entity
@Table(name = "diseases")
class Disease(
    @Id
    @Column(length = 100)
    val code: String,

    @Column(name = "display_name", nullable = false)
    var displayName: String,

    @Column(nullable = false, columnDefinition = "TEXT")
    var description: String,

    @Column(name = "treatment_md", nullable = false, columnDefinition = "TEXT")
    var treatmentMd: String,

    @Column(name = "materials_md", nullable = false, columnDefinition = "TEXT")
    var materialsMd: String,

    @Column(name = "prevention_md", nullable = false, columnDefinition = "TEXT")
    var preventionMd: String,

    @Column(name = "created_at", nullable = false, updatable = false)
    val createdAt: OffsetDateTime = OffsetDateTime.now(),

    @Column(name = "updated_at", nullable = false)
    var updatedAt: OffsetDateTime = OffsetDateTime.now(),
) {
    override fun equals(other: Any?): Boolean {
        if (this === other) return true
        if (other !is Disease) return false
        return code == other.code
    }

    override fun hashCode(): Int = javaClass.hashCode()
}