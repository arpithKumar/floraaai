package com.floraai.exception

class ResourceNotFoundException(resource: String, id: String) :
    FloraaiException("$resource not found: $id")