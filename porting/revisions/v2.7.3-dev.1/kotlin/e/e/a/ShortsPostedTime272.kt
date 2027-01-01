package e.e.a

import java.time.Instant
import java.time.LocalDateTime
import java.time.OffsetDateTime
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.time.format.DateTimeParseException

/** Exact wire-time rule; the Java caller retains its existing ABI and formatters. */
fun parse(raw: String?, seconds: DateTimeFormatter, minutes: DateTimeFormatter): String? {
    if (raw == null) return null
    if (raw.length == 10 || raw.length == 13) {
        var digits = true
        var n = 0
        while (n < raw.length) {
            val c = raw[n]
            if (c < '0' || c > '9') {
                digits = false
                break
            }
            n++
        }
        if (digits) {
            val epoch = java.lang.Long.parseLong(raw)
            val instant = if (raw.length == 10) Instant.ofEpochSecond(epoch) else Instant.ofEpochMilli(epoch)
            return instant.atZone(ZoneId.systemDefault()).format(seconds)
        }
    }
    if (raw.length < 16 || raw[4] != '-' || raw[7] != '-' || raw[10] != 'T' || raw[13] != ':') return null
    val hasSeconds = raw.length >= 19 && raw[16] == ':'
    val fmt = if (hasSeconds) seconds else minutes
    val value = try {
        OffsetDateTime.parse(raw).atZoneSameInstant(ZoneId.systemDefault()).format(fmt)
    } catch (noOffset: DateTimeParseException) {
        try {
            LocalDateTime.parse(raw).format(fmt)
        } catch (invalid: DateTimeParseException) {
            return null
        }
    }
    return if (hasSeconds) value else StringBuilder(value).append(":--").toString()
}
