package com.floraai

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication

@SpringBootApplication
class FloraaiBackendApplication

fun main(args: Array<String>) {
    runApplication<FloraaiBackendApplication>(*args)
}
