package e.e.a;
/** Current transfer data. Enclosing declaration is compile-only. */
final class PlaybackTransfer221 {
    static final class Transfer {
        boolean committing, playing, resumeOnCancel, toPopup;
        String id, token;
        long position;
        Object source, sourcePlayer, target, targetPlayer;
        float speed;
        Runnable timeout;
        Transfer() {}
    }
}
