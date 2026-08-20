package com.floraai.exception

class InvalidRefreshTokenException(reason: String) :
    FloraaiException("Refresh token is invalid: $reason")