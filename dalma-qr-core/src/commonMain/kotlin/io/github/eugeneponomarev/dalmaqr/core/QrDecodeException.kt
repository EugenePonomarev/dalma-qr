package io.github.eugeneponomarev.dalmaqr.core

/** Thrown when a QR matrix is malformed or cannot be decoded. */
public class QrDecodeException(
    message: String,
) : IllegalArgumentException(message)
