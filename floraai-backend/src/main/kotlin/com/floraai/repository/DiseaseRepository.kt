package com.floraai.repository

import com.floraai.entity.Disease
import org.springframework.data.jpa.repository.JpaRepository

interface DiseaseRepository : JpaRepository<Disease, String>