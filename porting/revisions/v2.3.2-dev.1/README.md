# v2.3.2-dev.1 — ambient sampling pacing

Reported on SC-52D / Android 16: comment motion judder while ambient is enabled; disabling it reduces long callback gaps. This is a bounded first candidate, not a confirmed root-cause fix.

Keep TextureView access on its original thread. Measure synchronous readback duration using uptimeMillis, apply a minimum successful sampling interval of 125/250/500/1000 ms for <4/4–7/8–15/16+ ms readback duration, recover by 50 ms per successful sample, and honor slower configured intervals. Retry and lifecycle paths are unchanged. The cap is shared across ambient TextureView layers (main looper); SurfaceView's existing asynchronous PixelCopy path is preserved, but its success scheduling may inherit the cap. Color extraction, geometry, effect intensity and comment engine are unchanged. Fast setting values can become less responsive; the device test must verify the tradeoff.

At build time match the exact cumulative smali structure or fail closed. Only the ambient Layer class and two version-display classes may differ from the verified v2.3.1 MPP. Preserve all other MPP members, including host patch code, native method DEX and repaired Cast SDK. Compare the emitted disassembly with the published stable MPP. No stock APK or private signing key is needed. Device playback and Morphe application are not verified by this CI.
