package e.e.a.internal.survival;

/** Rational 60Hz fixed step. No frame assumes the physical display rate. */
final class GameClock {
    private long previous = Long.MIN_VALUE, fraction;
    void clear() { previous = Long.MIN_VALUE; fraction = 0; }
    int steps(long nanos) {
        if (previous == Long.MIN_VALUE || nanos < previous) { previous = nanos; fraction = 0; return 0; }
        long elapsed = Math.min(nanos - previous, 100000000L);
        previous = nanos;
        fraction += elapsed * 60L;
        int steps = (int)(fraction / 1000000000L);
        fraction -= steps * 1000000000L;
        return steps;
    }
}
