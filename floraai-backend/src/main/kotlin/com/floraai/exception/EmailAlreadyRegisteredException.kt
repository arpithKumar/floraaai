package com.floraai.exception

class EmailAlreadyRegisteredException(email: String) :
    FloraaiException("An account with email '$email' already exists")